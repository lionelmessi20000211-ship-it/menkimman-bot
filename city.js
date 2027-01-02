(() => {
  const host = document.getElementById("cityGame"),
    shell = document.getElementById("arcade"),
    root = host.attachShadow({ mode: "open" });
  const group = telegramStartParam.startsWith("cityg_")
    ? telegramStartParam.slice(6)
    : "";
  const levels = [
    "",
    "Kulba",
    "Paxsa uy",
    "G‘ishtli uy",
    "Hovli",
    "Kottej",
    "Mahalla",
    "Ko‘p qavatli uy",
    "Mehmonxona",
    "Biznes markazi",
    "Teleminora",
    "Toshkent City",
    "Kelajak shahri",
  ];
  const name = (n) => levels[Math.log2(n)] || "Megapolis";
  let dispose;
  for (const event of ["clubexit", "close"])
    shell.addEventListener(event, () => dispose?.());
  window.openCity = () => {
    dispose?.();
    root.innerHTML = `<style>
*{box-sizing:border-box} [hidden]{display:none!important}
main{margin-top:10px;overflow:hidden;background:#073c44;color:#fff9e1;border-radius:19px;font:600 14px system-ui;user-select:none}
header,footer,nav{display:flex;align-items:center;gap:6px;padding:9px}
header{justify-content:space-between;padding:13px 10px 4px}
h2{font:900 17px/1.1 system-ui;letter-spacing:.7px;margin:0;text-align:left}
em{font:900 24px/1 system-ui;display:block;color:#ffda74}
header div{font-size:11px;color:#b1e6db}b{display:block;font-size:18px;color:#fff}
canvas{width:100%;display:block;touch-action:none;cursor:grab}
button{font:700 13px system-ui;cursor:pointer;border:1px solid #508987;background:#17545a;color:#fff;min-height:41px;border-radius:12px;flex:1;padding:3px;touch-action:manipulation}
button:active{transform:scale(.95)}button:disabled{opacity:.55}
#group,#yes,#resume{background:#ffda74;color:#263c37;border:0}
#status{font-size:13px;min-height:22px;margin:1px 6px;color:#fff2c8}
#pad{padding:5px 12px}#pad button{font-size:23px;min-height:38px;background:#104950}
footer{padding-top:0}#group{flex:1.9}#sound{flex:0 0 39px}
#level{font-size:13px;padding:5px 0;color:#a1f1ca}
progress{width:86%;height:6px;display:block;margin:5px auto;accent-color:#c0ee90}
#modal{padding:16px 12px}h3{margin:5px;font-size:22px}
p{line-height:1.5}ol{max-height:38dvh;overflow:auto;text-align:left;padding:0 8px;list-style:none}
li{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-bottom:1px solid #ffffff26;overflow-wrap:anywhere}
#modal button{width:100%;margin:4px 0}
@media(max-height:640px){canvas{width:81%;margin:auto}header{padding:6px 8px}nav,footer{padding:4px 7px}button{min-height:36px}}
</style>
<main><header><h2>MAHALLA<em>2048</em></h2><div>Ball<b id="score">0</b></div><div>Rekord<b id="best">–</b></div><button id="sound" aria-label="Ovoz"></button></header>
<section id="game"><canvas width="960" height="800" aria-label="Shahar maydoni"></canvas>
<div id="level"></div><progress max="11" value="1"></progress>
<nav id="pad"><button data-d="L" aria-label="Chapga">↖</button><button data-d="U" aria-label="Yuqoriga">↗</button><button data-d="D" aria-label="Pastga">↙</button><button data-d="R" aria-label="O‘ngga">↘</button></nav>
<div id="status" role="status">Shahar yuklanmoqda…</div>
<nav><button id="rank">Reyting</button><button id="group">Guruhda o‘ynash</button></nav>
<footer><button id="restart">Yangi o‘yin</button><button id="invite">Taklif qilish</button></footer></section>
<section id="modal" hidden><h3></h3><p></p><ol></ol><button id="local" hidden></button><button id="yes" hidden></button><button id="resume">Orqaga</button></section></main>`;
    const $ = (id) => root.getElementById(id),
      c = root.querySelector("canvas"),
      g = c.getContext("2d");
    g.scale(2, 2);
    let active = true,
      busy = false,
      state = null,
      queued = null,
      frame = 0,
      pointer,
      local = !!group,
      version = 0,
      muted = mkStore.getItem("cityMute") === "1",
      ac;
    function sound(init, merge = false) {
      if (muted || settings.quiet || !settings.sound) return;
      try {
        if (init) {
          ac ??= new AudioContext();
          ac.resume().catch(() => {});
          return;
        }
        if (!ac) return;
        const o = ac.createOscillator(),
          v = ac.createGain(),
          t = ac.currentTime;
        o.type = "sine";
        o.frequency.setValueAtTime(merge ? 490 : 245, t);
        o.frequency.exponentialRampToValueAtTime(merge ? 980 : 155, t + 0.09);
        v.gain.setValueAtTime(0.001, t);
        v.gain.linearRampToValueAtTime(0.001 * settings.volume, t + 0.007);
        v.gain.exponentialRampToValueAtTime(0.0001, t + 0.15);
        o.connect(v).connect(ac.destination);
        o.start();
        o.stop(t + 0.16);
      } catch {}
    }
    function speaker() {
      $("sound").textContent = muted ? "🔇" : "🔊";
    }
    speaker();
    $("sound").onclick = () => {
      muted = !muted;
      mkStore.setItem("cityMute", muted ? "1" : "0");
      speaker();
      sound(true);
      sound(false, true);
    };
    function poly(color, ...pts) {
      g.fillStyle = color;
      g.beginPath();
      g.moveTo(...pts[0]);
      for (let i = 1; i < pts.length; i++) g.lineTo(...pts[i]);
      g.closePath();
      g.fill();
    }
    function oval(x, y, w, h, color) {
      g.beginPath();
      g.ellipse(x, y, w, h, 0, 0, 7);
      g.fillStyle = color;
      g.fill();
    }
    function text(s, x, y, size, color) {
      g.fillStyle = color;
      g.font = "800 " + size + "px system-ui";
      g.textAlign = "center";
      g.fillText(s, x, y);
    }
    function block(x, y, w, h, top, left, right) {
      const d = w * 0.54,
        b = y - h;
      poly(left, [x - w, b], [x, b + d], [x, y + d], [x - w, y]);
      poly(right, [x, b + d], [x + w, b], [x + w, y], [x, y + d]);
      poly(top, [x - w, b], [x, b - d], [x + w, b], [x, b + d]);
    }
    function tree(x, y, r) {
      oval(x + 3, y, r, 3, "#285c424d");
      g.fillStyle = "#865939";
      g.fillRect(x - 2, y - 11, 4, 11);
      oval(x, y - r - 4, r, r * 1.32, "#19785b");
      oval(x - 2, y - r - 7, r * 0.83, r, "#4db866");
      oval(x - 4, y - r - 10, r * 0.43, r * 0.58, "#b0dc53");
    }
    function tower(x, y, w, h, floors, teal) {
      block(
        x,
        y,
        w,
        h,
        "#fff3c8",
        teal ? "#63bbbe" : "#ffda97",
        teal ? "#256786" : "#c58564",
      );
      for (let j = 0; j < floors; j++)
        for (let side of [-1, 1])
          for (let k = 0; k < 3; k++) {
            const a = x + side * (3 + k * w * 0.3),
              b = y + w * 0.54 - 4 - k * w * 0.162 - j * (h / floors);
            poly(
              (j + k) % 3 === 0 ? "#fff28e" : "#244c67",
              [a, b],
              [a + side * 4, b - 2],
              [a + side * 4, b - 7],
              [a, b - 5],
            );
          }
      block(x, y - h - 1, w * 0.65, 3, "#bce9df", "#70abb6", "#347391");
    }
    function cottage(x, y, w, h, roof) {
      block(x, y, w, h, "#ffde9a", "#ffdfac", "#c89568");
      const b = y - h,
        d = w * 0.55;
      poly(
        roof,
        [x - w - 3, b],
        [x - 1, b - w * 0.91],
        [x + w + 3, b],
        [x, b + d + 2],
      );
      poly("#652f354f", [x - 1, b - w * 0.91], [x + w + 3, b], [x, b + d + 2]);
      poly(
        "#ffffff40",
        [x - w - 3, b],
        [x - 1, b - w * 0.91],
        [x - 8, b - d / 2],
      );
      poly(
        "#613d36",
        [x - 12, y + d - 6],
        [x - 12, y + d - 18],
        [x - 5, y + d - 15],
        [x - 5, y + d - 2],
      );
      poly(
        "#ffe66d",
        [x + 5, b + d + 2],
        [x + 13, b + d - 2],
        [x + 13, b + d + 5],
        [x + 5, b + d + 9],
      );
    }
    function building(n, x, y, scale = 1) {
      const l = Math.log2(n);
      g.save();
      g.translate(x, y);
      g.scale(scale, scale);
      oval(3, 1, 36, 12, "#274b4245");
      if (l < 7) {
        tree(-27, -3, 6 + l * 0.5);
        if (l >= 4) cottage(18, -7, 15, 15, "#269597");
        cottage(
          l >= 4 ? -7 : 0,
          1,
          16 + Math.min(4, l) * 2,
          14 + l * 1.7,
          [
            "",
            "#bf8536",
            "#e8793f",
            "#ce4535",
            "#217997",
            "#2357a3",
            "#304c78",
          ][l],
        );
        if (l >= 3) tree(28, 1, 6);
        if (l === 6) cottage(12, 9, 12, 12, "#ec9144");
      } else if (l === 10) {
        block(0, 1, 24, 7, "#e8e2c7", "#af916a", "#856854");
        poly(
          "#faf6de",
          [-13, -4],
          [0, -93],
          [13, -4],
          [4, -6],
          [0, -53],
          [-5, -4],
        );
        block(0, -53, 17, 8, "#eafafa", "#27a2af", "#17648c");
        oval(0, -92, 3, 3, "#ff6553");
      } else {
        if (l >= 9) tower(17, -5, 16, 47, 4, true);
        const h = l === 7 ? 34 : l === 8 ? 46 : l === 9 ? 61 : 78;
        tower(-5, 0, 21, h, Math.floor(h / 10), l >= 9);
        if (l >= 11) block(-5, -h - 3, 10, 9, "#fff4af", "#f2ae38", "#be7441");
        tree(-31, 1, 6);
      }
      g.restore();
    }
    function badge(n, x, y, scale) {
      g.save();
      g.translate(x, y);
      g.scale(scale, scale);
      const l = Math.log2(n);
      const w = String(n).length * 5.7 + 11;
      g.fillStyle = "#103538ee";
      g.beginPath();
      if (g.roundRect) g.roundRect(-w, 9, 2 * w, 21, 8);
      else g.rect(-w, 9, 2 * w, 21);
      g.fill();
      text(n, 0, 25, 17, l > 8 ? "#ffe76d" : "#fff");
      g.restore();
    }
    const pos = (i) => [
      240 + ((i % 4) - Math.floor(i / 4)) * 56,
      139 + ((i % 4) + Math.floor(i / 4)) * 31,
    ];
    function scene() {
      const sky = g.createLinearGradient(0, 0, 0, 400);
      sky.addColorStop(0, "#073c44");
      sky.addColorStop(0.42, "#208b96");
      sky.addColorStop(1, "#095565");
      g.fillStyle = sky;
      g.fillRect(0, 0, 480, 400);
      for (let i = 0; i < 54; i++)
        oval(
          (i * 317) % 480,
          48 + ((i * 135) % 350),
          5 + (i % 8),
          1.3,
          "#a6f6f344",
        );
      for (const [x, y, k] of [
        [72, 99, 0.85],
        [415, 320, 0.62],
      ]) {
        g.save();
        g.translate(x, y);
        g.scale(k, k);
        oval(0, 4, 26, 5, "#063f5777");
        poly("#d88a44", [-21, -2], [22, -2], [13, 6], [-13, 6]);
        poly("#ffefd5", [-1, -40], [-1, -6], [-18, -6]);
        poly("#ffb450", [2, -31], [17, -6], [2, -6]);
        g.restore();
      }
      oval(240, 259, 183, 107, "#00273745");
      block(240, 253, 226, 20, "#406966", "#886447", "#594e45");
      block(240, 235, 226, 7, "#426f62", "#80a445", "#57852b");
      for (let i = 0; i < 16; i++) {
        let [x, y] = pos(i);
        block(
          x,
          y,
          54,
          5,
          (i + Math.floor(i / 4)) % 2 ? "#9bd66f" : "#b2df79",
          "#79b55a",
          "#6ca353",
        );
        for (let j = 0; j < 4; j++)
          oval(
            x - 22 + j * 12,
            y - 4 + ((i * j * 7) % 11),
            2,
            1.2,
            "#5a9d4855",
          );
      }
      for (const [x, y] of [
        [46, 219],
        [439, 219],
        [176, 332],
        [300, 338],
      ])
        tree(x, y, 7);
    }
    const terrain = document.createElement("canvas");
    terrain.width = 960;
    terrain.height = 800;
    scene();
    terrain.getContext("2d").drawImage(c, 0, 0);
    function draw(s, old = null, p = 1) {
      g.drawImage(terrain, 0, 0, 480, 400);
      const objects = [];
      if (p < 0.64 && old) {
        const f = 1 - (1 - p / 0.64) ** 3;
        for (const [a, b] of s.paths) {
          const [x, y] = pos(a),
            [xx, yy] = pos(b);
          objects.push([old.cells[a], x + (xx - x) * f, y + (yy - y) * f, 1]);
        }
      } else {
        const f = Math.max(0, (p - 0.64) / 0.36);
        s.cells.forEach((v, i) => {
          if (!v) return;
          const [x, y] = pos(i),
            merge = p < 1 && s.paths.filter((t) => t[1] === i).length === 2;
          objects.push([
            v,
            x,
            y,
            i === s.spawn ? f : merge ? 1 + 0.18 * Math.sin(f * Math.PI) : 1,
          ]);
          if (merge)
            for (let k = 0; k < 8; k++)
              oval(
                x + Math.cos(k * 0.785) * 40 * f,
                y - 18 - Math.sin(k * 0.785) * 38 * f,
                3 * (1 - f),
                3 * (1 - f),
                "#fffaba",
              );
        });
      }
      objects.sort((a, b) => a[2] - b[2]);
      for (const o of objects) building(...o);
      for (const o of objects) badge(...o);
    }
    async function api(action, extra = {}) {
      const abort = new AbortController(),
        timeout = setTimeout(() => abort.abort(), 9000);
      try {
        const res = await fetch("/api/city", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          signal: abort.signal,
          body: JSON.stringify({ auth: initData, group, action, ...extra }),
        });
        if (!res.ok) throw Error();
        const data = await res.json();
        if (data.error) throw Error(data.error);
        return data;
      } finally {
        clearTimeout(timeout);
      }
    }
    function modal(title, desc, action, callback) {
      version++;
      queued = null;
      $("game").hidden = true;
      $("modal").hidden = false;
      root.querySelector("h3").textContent = title;
      root.querySelector("p").textContent = desc;
      root.querySelector("ol").replaceChildren();
      $("local").hidden = true;
      $("yes").hidden = !action;
      $("yes").textContent = action || "";
      $("yes").onclick = callback;
    }
    function closeModal() {
      version++;
      $("game").hidden = false;
      $("modal").hidden = true;
    }
    $("resume").onclick = closeModal;
    function fresh() {
      closeModal();
      change("restart");
    }
    $("restart").onclick = () => {
      if (!busy)
        modal(
          "Yangi shahar?",
          "Hozirgi shahar o‘chadi. Rekordingiz saqlanadi.",
          "Yangidan boshlash",
          fresh,
        );
    };
    async function board() {
      modal("Reyting", "Yuklanmoqda…");
      const id = version;
      try {
        const data = await api("board", { local });
        if (!active || id !== version) return;
        root.querySelector("p").textContent =
          (local ? "Guruh" : "Umumiy") + " · Sizning rekordingiz " + data.own;
        $("local").hidden = !group;
        $("local").textContent = local ? "Umumiy reyting" : "Guruh reytingi";
        if (!data.top.length)
          root.querySelector("p").textContent += " · Hali rekord yo‘q";
        data.top.forEach(([who, score], i) => {
          const li = document.createElement("li"),
            b = document.createElement("b");
          li.textContent = i + 1 + ". " + who;
          b.textContent = score;
          li.append(b);
          root.querySelector("ol").append(li);
        });
      } catch {
        if (active && id === version)
          root.querySelector("p").textContent = "Ulanish uzildi.";
      }
    }
    $("local").onclick = () => {
      local = !local;
      board();
    };
    $("rank").onclick = board;
    function finish(old, s) {
      busy = false;
      if (s.over) {
        $("status").textContent = "Yurish qolmadi · Yangi o‘yin boshlang";
        modal(
          "Shahar qurildi!",
          name(Math.max(...s.cells)) + " · " + s.score + " ball",
          "Yana o‘ynash",
          fresh,
        );
      } else if (
        old &&
        Math.max(...old.cells) < 2048 &&
        Math.max(...s.cells) >= 2048
      )
        modal(
          "Toshkent City!",
          "2048 ga yetdingiz. 4096 uchun davom eting!",
          "Davom etish",
          closeModal,
        );
      else if (queued) {
        const d = queued;
        queued = null;
        move(d);
      }
    }
    async function change(action, dir) {
      if (busy || !active) return;
      busy = true;
      const old = state;
      try {
        const s = await api(action, { dir, rev: old?.rev });
        if (!active) return;
        state = s;
        $("score").textContent = s.score;
        $("best").textContent = s.best;
        const top = Math.max(...s.cells);
        $("level").textContent =
          name(top) +
          " · " +
          top +
          (top < 2048 ? "  →  " + name(top * 2) + " · " + top * 2 : "");
        root.querySelector("progress").value = Math.log2(top);
        $("status").textContent = s.gain
          ? "+" + s.gain + " ball · " + s.score + " jami"
          : action === "move" && !s.paths.length
            ? "Boshqa yo‘nalishni tanlang"
            : "Bir xil binolarni birlashtirish uchun suring";
        if (!s.paths.length || !old) {
          draw(s);
          finish(old, s);
          return;
        }
        sound(false, !!s.gain);
        const start = performance.now();
        function animate(now) {
          if (!active) return;
          const t =
            settings.motion === false
              ? 1
              : Math.min(1, Math.max(0, (now - start) / 255));
          draw(s, old, t);
          if (t < 1) frame = requestAnimationFrame(animate);
          else finish(old, s);
        }
        frame = requestAnimationFrame(animate);
      } catch (e) {
        busy = false;
        queued = null;
        if (active)
          $("status").textContent =
            (e.name === "Error" && e.message ? e.message : "Aloqa uzildi.") +
            " · Qayta urinish ↻";
      }
    }
    $("status").onclick = () => {
      if (!busy) change("open");
    };
    function move(d) {
      if (!active || $("game").hidden) return;
      sound(true);
      if (busy) {
        queued = d;
        return;
      }
      if (!state) return change("open");
      if (state.over) return finish(null, state);
      change("move", d);
    }
    for (const b of root.querySelectorAll("[data-d]"))
      b.onclick = () => move(b.dataset.d);
    c.onpointerdown = (e) => {
      if (!e.isPrimary) return;
      pointer = [e.clientX, e.clientY];
      c.setPointerCapture(e.pointerId);
    };
    c.onpointercancel = () => (pointer = null);
    c.onpointerup = (e) => {
      if (!pointer || !e.isPrimary) return;
      const x = e.clientX - pointer[0],
        y = e.clientY - pointer[1];
      pointer = null;
      if (Math.hypot(x, y) < 16) return;
      if (Math.abs(y) < Math.abs(x) * 0.3) move(x < 0 ? "L" : "R");
      else if (Math.abs(x) < Math.abs(y) * 0.3) move(y < 0 ? "U" : "D");
      else move(y < 0 ? (x < 0 ? "L" : "U") : x < 0 ? "D" : "R");
    };
    function key(e) {
      const d = {
        ArrowLeft: "L",
        ArrowRight: "R",
        ArrowUp: "U",
        ArrowDown: "D",
      }[e.key];
      if (d && !e.repeat) {
        e.preventDefault();
        move(d);
      }
    }
    document.addEventListener("keydown", key);
    function open(url) {
      if (tg?.openTelegramLink) tg.openTelegramLink(url);
      else window.open(url, "_blank", "noopener");
    }
    $("group").onclick = () =>
      open((state?.base || "https://t.me/menkimman1Bot") + "?startgroup=drive");
    $("invite").onclick = () =>
      open(
        "https://t.me/share/url?url=" +
          encodeURIComponent(
            (state?.base || "https://t.me/menkimman1Bot") +
              "?startapp=" +
              (group ? "cityg_" + group : "city"),
          ) +
          "&text=" +
          encodeURIComponent("Mahalla 2048 · Kim kattaroq shahar quradi?"),
      );
    dispose = () => {
      active = false;
      version++;
      cancelAnimationFrame(frame);
      document.removeEventListener("keydown", key);
      ac?.close().catch(() => {});
      root.replaceChildren();
      dispose = null;
    };
    change("open");
  };
})();
