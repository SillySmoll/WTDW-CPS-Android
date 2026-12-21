// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Copyright (c) 2026 SillySmoll (West Tennessee Digital Wireless): run as the app's document-start script
// Web Serial (navigator.serial) and file downloads inside the WTDW CPS & Flasher Android app. The app's WebView has
// neither Web Serial nor WebUSB, so the app drives the programming cable's USB-serial chip itself
// (usb-serial-for-android: CH340/CH341, FTDI, CP210x, PL2303, CDC-ACM; SerialBridge.kt) and this script gives the
// pages the same port API over window.AndroidSerial (calls, strings only) and window.__androidSerial (the app's
// answers and events). The flasher and the codeplug editor then run unchanged: they see "serial" in navigator.
// A download link (dom.js download(): <a download href="blob:...">) is saved by the app instead (FilesBridge.kt).
// Based on static/js/flasher/nativeserial.js, as a plain script so it runs before the pages' modules.
(() => {
	"use strict";
	const bridge = window.AndroidSerial;
	const files = window.AndroidFiles;

	const toBase64 = (bytes) => {
		let s = "";
		for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
		return btoa(s);
	};
	const fromBase64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

	if (bridge && !("serial" in navigator)) {
		// An asynchronous call: the app answers __androidSerial.answer(call, error, value), error "" or "Name|message"
		let calls = 0;
		const waiting = new Map();
		const call = (method, ...args) => new Promise((resolve, reject) => {
			const id = ++calls;
			waiting.set(id, { resolve, reject });
			try {
				bridge[method](id, ...args);
			} catch (e) {
				waiting.delete(id);
				reject(e);
			}
		});

		const ports = new Map();	// the app's device id -> its one port object (a page compares ports it was given)

		class NativeSerialPort extends EventTarget {
			constructor(info) {
				super();
				this.info = info;
				this.readable = null;
				this.writable = null;
				this.isOpen = false;
				this.ctl = null;	// the readable's controller while it takes data
			}

			getInfo() { return { usbVendorId: this.info.vid, usbProductId: this.info.pid }; }

			async open({ baudRate = 115200 } = {}) {
				if (this.isOpen) throw new DOMException("The port is already open.", "InvalidStateError");
				await call("open", this.info.id, baudRate);
				this.isOpen = true;
				this.readable = new ReadableStream({ start: (c) => { this.ctl = c; }, cancel: () => { this.ctl = null; } });
				this.writable = new WritableStream({ write: (chunk) => this.send(chunk) });
			}

			// The cable's control lines: the bridge sets DTR and RTS when it opens; a page asking for them gets no error
			async setSignals() {}

			received(bytes) {
				try { this.ctl?.enqueue(bytes); } catch { /* the stream ended */ }
			}

			// As Web Serial after a fatal error (the cable unplugged): no readable, so a reader loop ends
			failed(message) {
				const c = this.ctl;
				this.ctl = null;
				this.readable = null;
				c?.error(new DOMException(message, "NetworkError"));
				this.dispatchEvent(new Event("disconnect"));
			}

			async send(chunk) {
				const data = chunk instanceof Uint8Array ? chunk :
					new Uint8Array(chunk.buffer ?? chunk, chunk.byteOffset ?? 0, chunk.byteLength);
				if (data.length) await call("write", this.info.id, toBase64(data));
			}

			// As Web Serial: a port whose readable or writable is locked refuses to close
			async close() {
				if (this.readable?.locked || this.writable?.locked)
					throw new DOMException("A stream of the port is locked.", "InvalidStateError");
				if (!this.isOpen) return;
				this.isOpen = false;
				const c = this.ctl;
				this.ctl = null;
				this.readable = null;
				this.writable = null;
				try { c?.close(); } catch { /* already ended */ }
				await call("close", this.info.id);
			}

			async forget() {}
		}

		const portOf = (info) => {
			if (!ports.has(info.id)) ports.set(info.id, new NativeSerialPort(info));
			return ports.get(info.id);
		};

		window.__androidSerial = {
			answer(id, error, value) {
				const w = waiting.get(id);
				if (!w) return;
				waiting.delete(id);
				if (!error) return w.resolve(value);
				const at = error.indexOf("|");
				w.reject(new DOMException(at < 0 ? error : error.slice(at + 1), at < 0 ? "NetworkError" : error.slice(0, at)));
			},
			data(device, base64) { ports.get(device)?.received(fromBase64(base64)); },
			error(device, message) { ports.get(device)?.failed(message); },
		};

		// navigator.serial's requestPort and getPorts. requestPort shows the app's own list when several cables match
		// (Web Serial filters: their usbVendorId), then Android's USB permission dialog
		class NativeSerial extends EventTarget {
			async requestPort({ filters = [] } = {}) {
				const vids = filters.map((f) => f.usbVendorId).filter((v) => v !== undefined);
				return portOf(JSON.parse(await call("request", JSON.stringify(vids))));
			}

			async getPorts() {
				return JSON.parse(bridge.ports()).map(portOf);
			}
		}
		Object.defineProperty(Navigator.prototype, "serial", { value: new NativeSerial(), configurable: true });
	}

	if (files) {
		// A download the page starts with a link: the app saves it (Downloads/WTDW) and says where
		document.addEventListener("click", async (e) => {
			const a = e.target instanceof Element ? e.target.closest("a[download]") : null;
			if (!a || !/^(blob|data):/.test(a.href)) return;
			e.preventDefault();
			e.stopImmediatePropagation();
			try {
				const blob = await (await fetch(a.href)).blob();
				const err = files.save(a.getAttribute("download") || "download.bin", blob.type || "",
					toBase64(new Uint8Array(await blob.arrayBuffer())));
				if (err) alert(err);
			} catch (x) {
				alert("Could not save the file: " + x.message);
			}
		}, true);
	}
})();
