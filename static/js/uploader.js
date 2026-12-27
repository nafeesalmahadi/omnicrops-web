// Choosing, trimming and sending leaf photos. Without JavaScript the form still works.
(() => {
  const form = document.getElementById("uploader");
  if (!form) return;
  const q = (s, el = form) => el.querySelector(s), t = form.dataset, max = +t.max;
  const drop = q("[data-drop]"), list = q("[data-picked]"), error = q("[data-error]"), send = q("[data-send]"), working = q("[data-working]");
  const pick = document.getElementById("photos"), shot = document.getElementById("shot"), trim = document.getElementById("trim"), cam = document.getElementById("camera");
  let photos = [];   // {blob, url}
  const say = (text) => { error.textContent = text || ""; error.hidden = !text; };

  async function add(chosen) {
    const files = [...chosen]; say("");   // copy first: the browser empties the list when the field is cleared
    for (const f of files) {
      if (photos.length >= max) { say(t.tLimit); break; }
      const blob = await prepare(f);
      if (!blob) { say(t.tWrong); continue; }
      photos.push({ blob, url: URL.createObjectURL(blob) });
    }
    draw();
  }

  // Large phone photos are made smaller before they are sent. This saves mobile data.
  async function prepare(file) {
    let bitmap;
    try { bitmap = await createImageBitmap(file, { imageOrientation: "from-image" }); } catch (e) { return null; }
    const known = ["image/jpeg", "image/png", "image/webp"].includes(file.type), long = Math.max(bitmap.width, bitmap.height);
    if (known && file.size < 2.5e6) return file;
    return toBlob(bitmap, 0, 0, bitmap.width, bitmap.height, Math.min(1, 1800 / long));
  }
  function toBlob(source, x, y, w, h, scale = 1) {
    const c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w * scale)); c.height = Math.max(1, Math.round(h * scale));
    const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(source, x, y, w, h, 0, 0, c.width, c.height);
    return new Promise((r) => c.toBlob(r, "image/jpeg", .93));
  }

  function draw() {
    list.replaceChildren(...photos.map((p, i) => {
      const li = document.createElement("li"), img = new Image(), row = document.createElement("div"), a = document.createElement("button"), b = document.createElement("button");
      img.src = p.url; img.alt = ""; a.type = b.type = "button"; a.textContent = t.tTrim; b.textContent = t.tRemove;
      a.onclick = () => openTrim(i); b.onclick = () => { URL.revokeObjectURL(p.url); photos.splice(i, 1); draw(); };
      row.append(a, b); li.append(img, row); return li;
    }));
    list.hidden = !photos.length; drop.classList.toggle("has", photos.length > 0); form.classList.toggle("ready", photos.length > 0);
    send.textContent = photos.length > 1 ? t.tMany : t.tOne;
  }

  pick.addEventListener("change", () => { add(pick.files); pick.value = ""; });
  shot.addEventListener("change", () => { add(shot.files); shot.value = ""; });
  ["dragenter", "dragover"].forEach((e) => drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((e) => drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", (e) => add(e.dataTransfer.files));
  addEventListener("paste", (e) => { if (e.clipboardData?.files.length) add(e.clipboardData.files); });

  // camera: phones open their camera app, computers use the webcam
  let stream;
  const video = cam.querySelector("video"), off = () => { stream?.getTracks().forEach((k) => k.stop()); stream = null; };
  q("[data-camera]").addEventListener("click", async () => {
    if (matchMedia("(pointer: coarse)").matches || !navigator.mediaDevices?.getUserMedia) return shot.click();
    try { stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1920 } } }); } catch (e) { return say(t.tCamera); }
    say(""); video.srcObject = stream; cam.showModal(); video.play();
  });
  cam.addEventListener("close", off);
  cam.querySelector("[data-snap]").addEventListener("click", async () => { if (!video.videoWidth) return; const b = await toBlob(video, 0, 0, video.videoWidth, video.videoHeight); cam.close(); add([new File([b], "camera.jpg", { type: "image/jpeg" })]); });
  document.querySelectorAll("dialog [data-close]").forEach((b) => b.addEventListener("click", () => b.closest("dialog").close()));

  // trim: a frame that can be moved and resized
  const image = trim.querySelector("[data-trim-img]"), frame = trim.querySelector("[data-trim-box]");
  let at = 0, r = { x: .1, y: .1, w: .8, h: .8 };
  const place = () => { frame.style.left = r.x * 100 + "%"; frame.style.top = r.y * 100 + "%"; frame.style.width = r.w * 100 + "%"; frame.style.height = r.h * 100 + "%"; };
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), min = .12;
  function openTrim(i) { at = i; r = { x: .1, y: .1, w: .8, h: .8 }; image.src = photos[i].url; place(); trim.showModal(); }
  frame.addEventListener("pointerdown", (e) => {
    e.preventDefault(); frame.setPointerCapture(e.pointerId);
    const corner = e.target.dataset.c, s = { ...r }, x0 = e.clientX, y0 = e.clientY, box = image.getBoundingClientRect();
    const move = (ev) => {
      const dx = (ev.clientX - x0) / box.width, dy = (ev.clientY - y0) / box.height;
      if (!corner) { r.x = clamp(s.x + dx, 0, 1 - s.w); r.y = clamp(s.y + dy, 0, 1 - s.h); }
      else {
        if (corner[1] === "e") r.w = clamp(s.w + dx, min, 1 - s.x); else { r.x = clamp(s.x + dx, 0, s.x + s.w - min); r.w = s.x + s.w - r.x; }
        if (corner[0] === "s") r.h = clamp(s.h + dy, min, 1 - s.y); else { r.y = clamp(s.y + dy, 0, s.y + s.h - min); r.h = s.y + s.h - r.y; }
      }
      place();
    };
    const up = () => { frame.removeEventListener("pointermove", move); };
    frame.addEventListener("pointermove", move); frame.addEventListener("pointerup", up, { once: true }); frame.addEventListener("pointercancel", up, { once: true });
  });
  frame.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (!d) return; e.preventDefault();
    if (e.shiftKey) { r.w = clamp(r.w + d[0] * .02, min, 1 - r.x); r.h = clamp(r.h + d[1] * .02, min, 1 - r.y); } else { r.x = clamp(r.x + d[0] * .02, 0, 1 - r.w); r.y = clamp(r.y + d[1] * .02, 0, 1 - r.h); }
    place();
  });
  trim.querySelector("[data-trim-ok]").addEventListener("click", async () => {
    const bmp = await createImageBitmap(photos[at].blob, { imageOrientation: "from-image" });
    const blob = await toBlob(bmp, r.x * bmp.width, r.y * bmp.height, r.w * bmp.width, r.h * bmp.height);
    URL.revokeObjectURL(photos[at].url); photos[at] = { blob, url: URL.createObjectURL(blob) }; trim.close(); draw();
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!photos.length) { drop.scrollIntoView({ block: "center" }); return pick.click(); }
    say(""); const data = new FormData(form); data.delete("photos");
    photos.forEach((p, i) => data.append("photos", p.blob, `leaf${i + 1}.jpg`));
    q("[data-scan]").src = photos[0].url; working.hidden = false; send.disabled = true;
    try {
      const res = await fetch(form.action, { method: "POST", body: data, headers: { "X-Requested-With": "fetch" } });
      const out = await res.json();
      if (out.url) { location.href = out.url; return; }
      say(out.error);
    } catch (err) { say(t.tNet); }
    working.hidden = true; send.disabled = false;
  });
  addEventListener("pageshow", () => { working.hidden = true; send.disabled = false; });
})();
