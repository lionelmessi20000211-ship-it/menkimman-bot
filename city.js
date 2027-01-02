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
  let dispose, lastSave = Promise.resolve(true);
  for (const event of ["clubexit", "close"])
    shell.addEventListener(event, () => dispose?.());
  window.openCity = () => {
    dispose?.();
    const icon = (path, angle = 0) =>
      `<svg aria-hidden="true" viewBox="0 0 24 24" style="transform:rotate(${angle}deg)"><path d="${path}"/></svg>`;
    root.innerHTML = `<style>
*{box-sizing:border-box} [hidden]{display:none!important}
:host{--ink:#102d39;--gold:#ffdc88;--edge:#ffffff29;display:block;height:100%;width:100%;overflow:auto;overscroll-behavior:none;background:#081f2c}
main{margin:auto;width:100%;height:100%;min-height:395px;max-width:850px;background:#0a2733;color:#fff9e9;font:600 14px system-ui;user-select:none;-webkit-user-select:none;text-align:center;display:flex;flex-direction:column}
button{font:inherit;color:inherit;cursor:pointer;min-height:42px;touch-action:manipulation;background:#183c49;border-radius:14px;border:1px solid var(--edge);padding:4px 7px;-webkit-tap-highlight-color:transparent}
button:active{transform:scale(.96);filter:brightness(1.25)}
button:disabled{opacity:.55}
header{display:flex;gap:8px;align-items:center;padding:8px 12px;background:linear-gradient(#081e2b,#102e3a);min-height:62px}
header button{min-width:40px;background:#ffffff0d;border-radius:50%;height:40px;min-height:40px;display:grid;place-items:center}
svg{display:block;width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
h2{font:900 clamp(13px,4.1vw,19px)/1 system-ui;letter-spacing:.7px;margin:0 auto 0 0;text-align:left}
em{font:900 1.32em/1.1 system-ui;display:block;color:var(--gold)}
header div{font-size:10px;text-transform:uppercase;color:#a8c6cd;letter-spacing:.6px;min-width:46px}
b{display:block;font-size:clamp(15px,4vw,20px);color:white;font-variant-numeric:tabular-nums;letter-spacing:0}
#best{color:var(--gold)}
#game{flex:1;min-height:0;display:flex;flex-direction:column;background:linear-gradient(#0e3243,#081c2b)}
#stage{position:relative;flex:1;min-height:0;display:flex;align-items:center;justify-content:center;container-type:size;overflow:hidden;background:linear-gradient(#487ea0,#fbd299 24%,#4b998e 35%,#125975 80%,#103444)}
canvas{width:100%;height:100%;max-width:106cqh;display:block;touch-action:none;cursor:grab}
#status{position:absolute;bottom:3px;left:0;right:0;font-size:clamp(11px,3.4vw,14px);color:#fff7d9;text-shadow:0 1px 4px #002130}
#level{font-size:14px;padding:7px 0 4px;color:#ffdf98}
progress{display:block;appearance:none;border:0;background:#255064;width:62%;height:4px;margin:2px auto 4px;border-radius:9px;overflow:hidden}
progress::-webkit-progress-bar{background:#255064}
progress::-webkit-progress-value{background:linear-gradient(90deg,#5bd5bd,#ffc766)}
#pad,footer{display:flex;gap:7px;padding:7px 12px}
#pad button{flex:1;display:grid;place-items:center;background:linear-gradient(#245567,#163c4c);box-shadow:inset 0 1px #ffffff20,0 3px #051b28;color:#bffdeb}
#pad svg{width:25px;height:25px;stroke-width:2.4}
footer{margin-top:3px;padding:6px 5px 9px;border-top:1px solid var(--edge);gap:0}
footer button{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;background:none;border:0;color:#c6dce0;font-size:clamp(10px,2.9vw,13px);padding:4px 1px;white-space:nowrap}
footer #group{flex:1.45;color:var(--gold)}
#modal{padding:16px;overflow:auto;flex:1}h3{margin:8px;font-size:24px}p{line-height:1.5}
ol{overflow:auto;margin:auto;padding:0;list-style:none;text-align:left}
li{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 4px;border-bottom:1px solid var(--edge);overflow-wrap:anywhere}
#modal button{width:100%;margin:6px 0}
#yes,#resume{background:var(--gold);color:var(--ink)}
@media(max-height:610px){header{min-height:48px;padding:3px 8px}#pad,footer{padding:3px 7px}#level{padding:3px}progress{display:none}footer button{gap:2px}#status{bottom:0}#pad button{min-height:36px}}
@media(max-width:350px){header{gap:5px;padding-inline:6px}header button{min-width:35px}h2{letter-spacing:0}header div{min-width:40px}}
@media(orientation:landscape) and (max-height:650px){main{min-height:260px;max-width:100%;display:grid;grid-template-columns:minmax(0,1fr) 235px;grid-template-rows:auto 1fr}header{grid-area:1/2;flex-wrap:wrap;gap:6px;padding:6px;justify-content:space-between}header div{order:5;width:43%}#game{display:contents}#stage{grid-area:1/1/3/2}#tools{grid-area:2/2;align-self:center}#modal{grid-area:1/1/3/2}footer{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}footer button,footer #group{font-size:10px;min-height:34px}footer svg{width:16px;height:16px}#pad{padding:4px}#level{font-size:12px}#status{font-size:10px}}
</style>
<main><header><button id="exitCity" aria-label="O‘yinlarga qaytish">${icon("M15 5l-7 7 7 7")}</button><h2>MAHALLA<em>2048</em></h2><div>Ball<b id="score">0</b></div><div>Rekord<b id="best">–</b></div><button id="sound" aria-label="Ovoz"></button></header>
<section id="game"><div id="stage"><canvas width="1200" height="1425" aria-label="Shahar maydoni"></canvas><div id="status" role="status">Shahar yuklanmoqda…</div></div>
<div id="tools"><div id="level"></div><progress max="11" value="1"></progress>
<nav id="pad">${["L", "U", "D", "R"].map((d, i) => '<button data-d="' + d + '" aria-label="' + ["Chapga", "Yuqoriga", "Pastga", "O‘ngga"][i] + '">' + icon("M5 19L19 5M6 5h13v13", [-90, 0, 180, 90][i]) + "</button>").join("")}</nav>
<footer><button id="rank">${icon("M7 4h10v6a5 5 0 0 1-10 0ZM7 6H3q0 6 4 6M17 6h4q0 6-4 6M12 15v5M8 20h8")}Reyting</button><button id="group">${icon("M3 20v-2a5 5 0 0 1 5-5h3a5 5 0 0 1 5 5v2M13 7a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0M17 4q5 3 0 6M18 13q4 1 3 7")}Guruhda o‘ynash</button><button id="invite">${icon("M3 11L21 3l-4 18-6-6-4 3v-5ZM7 13l10-7-6 9")}Taklif qilish</button><button id="restart">${icon("M4 5v6h6M4 11a8 8 0 1 1 2 7")}Yangi o‘yin</button></footer></div></section>
<section id="modal" hidden><h3></h3><p></p><ol></ol><button id="local" hidden></button><button id="yes" hidden></button><button id="resume">Orqaga</button></section></main>`;
    const $ = (id) => root.getElementById(id),
      c = root.querySelector("canvas");
    let g = c.getContext("2d");
    const style = document.createElement("style");
    style.textContent = `#arcade.cityWide{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;border-radius:0;background:#081f2c;overflow:hidden;box-sizing:border-box}#arcade.cityWide>header{display:none!important}`;
    shell.append(style);
    shell.classList.add("cityWide");
    $("exitCity").onclick = () => document.getElementById("clubBack").click();
    const inset = () => {
      const safe = tg?.safeAreaInset || {},
        content = tg?.contentSafeAreaInset || {};
      for (const side of ["top", "bottom", "left", "right"]) {
        const n = (safe[side] || 0) + (content[side] || 0);
        shell.style.setProperty(
          "--city-" + side,
          "max(env(safe-area-inset-" + side + ",0px), " + n + "px)",
        );
      }
    };
    style.textContent +=
      "#arcade.cityWide{padding:var(--city-top) var(--city-right) var(--city-bottom) var(--city-left)}";
    const events = [
      "safeAreaChanged",
      "contentSafeAreaChanged",
      "fullscreenChanged",
      "viewportChanged",
    ];
    const wasFull = tg?.isFullscreen,
      swipes = tg?.isVerticalSwipesEnabled;
    inset();
    try {
      tg?.expand?.();
      if (tg?.isVersionAtLeast?.("7.7") && swipes !== false)
        tg.disableVerticalSwipes?.();
      if (tg?.isVersionAtLeast?.("8.0")) {
        for (const e of events) tg.onEvent?.(e, inset);
        if (!wasFull) tg.requestFullscreen?.();
      }
    } catch {}
    const leaveCity = () => {
      try {
        for (const e of events) tg?.offEvent?.(e, inset);
        if (!wasFull && tg?.isFullscreen) tg.exitFullscreen?.();
        if (swipes !== false && tg?.isVersionAtLeast?.("7.7"))
          tg.enableVerticalSwipes?.();
      } catch {}
      for (const side of ["top", "bottom", "left", "right"])
        shell.style.removeProperty("--city-" + side);
      style.remove();
      shell.classList.remove("cityWide");
    };
    const density = Math.min(2.5, Math.max(1.5, window.devicePixelRatio || 1));
    c.width = 480*density;
    c.height = 570*density;
    g.scale(density,density);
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
      $("sound").innerHTML = icon(
        "M3 9h4l5-4v14l-5-4H3Z" +
          (muted ? "M16 9l6 6m0-6-6 6" : "M16 8q4 4 0 8M19 5q7 7 0 14"),
      );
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
    let seed = 5907;
    const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    function grad(y, h, ...colors) {
      const a = g.createLinearGradient(0, y, 0, y + h);
      colors.forEach((v, i) => a.addColorStop(i / (colors.length - 1), v));
      return a;
    }
    function sun(x, y, r, a, b) {
      const l = g.createRadialGradient(x, y, 0, x, y, r);
      l.addColorStop(0, a);
      l.addColorStop(1, b);
      return l;
    }
    function line(color, w, ...pts) {
      g.strokeStyle = color;
      g.lineWidth = w;
      g.beginPath();
      for (const p of pts) g.lineTo(...p);
      g.stroke();
    }
    function tree(x, y, r) {
      oval(x + 5, y, r * 1.45, 3, "#1b32166b");
      g.fillStyle = "#59351f";
      g.fillRect(x - 1.7, y - 12, 3.4, 12);
      for (let i = 0; i < 6; i++) {
        const u = x + Math.cos(i * 3.8) * r * 0.43,
          v = y - r * (1.25 + i * 0.19) - 2;
        oval(
          u,
          v,
          r * 0.82,
          r * 0.86,
          sun(u - 3, v - 4, r * 1.35, i > 3 ? "#c7da56" : "#7dad32", "#114932"),
        );
      }
    }
    function cottage(x, y, w, h, roof) {
      const d = w * 0.54,
        b = y - h;
      block(
        x,
        y,
        w,
        h,
        "#c08350",
        grad(b, h + d, "#a3673d", "#ffedc3", "#e9ac70"),
        grad(b, h + d, "#5e4136", "#c0865b", "#865648"),
      );
      for (const side of [-1, 1]) {
        g.save();
        g.transform(side, -0.54, 0, 1, x, y + d);
        g.fillStyle = "#563a2b";
        g.fillRect(0, -2, w, 2);
        if (side === -1) {
          g.fillStyle = "#674132";
          g.fillRect(3, -h * 0.78, w * 0.34, h * 0.78);
          g.fillStyle = "#372b2a";
          g.fillRect(4, -h * 0.7, w * 0.22, h * 0.7);
        }
        for (let k = 0; k < 2; k++) {
          if (side === -1 && !k) continue;
          const xx = w * (0.14 + k * 0.43),
            yy = -h * 0.69;
          g.fillStyle = "#543931";
          g.fillRect(xx - 1, yy - 1, w * 0.28 + 2, h * 0.39 + 2);
          g.fillStyle = "#ffda76";
          g.fillRect(xx, yy, w * 0.28, h * 0.39);
          g.fillStyle = "#79472a";
          g.fillRect(xx + w * 0.12, yy, 1, h * 0.4);
          g.fillRect(xx, yy + h * 0.18, w * 0.28, 0.9);
          g.fillStyle = "#ffebbd";
          g.fillRect(xx - 1, yy + h * 0.39 + 1, w * 0.28 + 2, 1.3);
        }
        g.restore();
      }
      const W = w + 3,
        H = W * 0.57;
      block(x, b + 1, W, 3, "#97634b", "#6a3421", "#402826");
      for (const face of [0, 1]) {
        g.save();
        g.transform(
          1,
          0.54,
          face ? -1 : 1,
          face ? 2.04 : 0.96,
          x - W / 2,
          b - W * 1.02,
        );
        g.fillStyle = roof;
        g.fillRect(0, 0, W, W / 2);
        g.fillStyle = face ? "#ffe5a524" : "#39193265";
        g.fillRect(0, 0, W, W / 2);
        for (let j = 0; j < W; j += 2.8) {
          g.fillStyle = "#36151c40";
          g.fillRect(j, 0, 0.9, W / 2);
          g.fillStyle = "#ffedca55";
          g.fillRect(j + 1, 0, 0.65, W / 2);
        }
        for (let j = 2; j < W / 2; j += 3) {
          g.fillStyle = "#44101d55";
          g.fillRect(0, j, W, 0.65);
        }
        g.restore();
      }
      poly("#f3c389", [x, b + H], [x + W * 0.5, b - W * 0.48], [x + W, b]);
      line("#5e3023", 2.7, [x, b + H], [x + W * 0.5, b - W * 0.48], [x + W, b]);
      line(
        "#ffbc76",
        2,
        [x - W / 2, b - W * 1.02],
        [x + W * 0.5, b - W * 0.48],
      );
      oval(x + W * 0.51, b + 1, 2, 2.5, "#523830");
      if (w > 21)
        block(
          x - w * 0.36,
          b - w * 0.58,
          3,
          9,
          "#653933",
          "#d68754",
          "#854531",
        );
    }
    function tower(x, y, w, h, floors, teal) {
      block(
        x,
        y,
        w,
        h,
        "#ddede7",
        grad(y - h, h, "#caecf1", "#659aa7"),
        grad(y - h, h, "#474e66", "#175069"),
      );
      for (const side of [-1, 1]) {
        g.save();
        g.transform(side, -0.54, 0, 1, x, y + w * 0.54);
        for (let j = 0; j < floors; j++) {
          let v = -h + (j * h) / floors;
          g.fillStyle = side === 1 ? "#7a8b92" : "#ffebca";
          g.fillRect(0, v, w, 1.7);
          for (let k = 0; k < 4; k++) {
            g.fillStyle =
              (j * 3 + k + side) % 5 === 0
                ? "#ffcd67"
                : teal
                  ? side === 1
                    ? "#163251"
                    : "#257899"
                  : side === 1
                    ? "#392e43"
                    : "#47636a";
            g.fillRect(1 + (w * k) / 4, v + 2, w / 4 - 1.3, h / floors - 3);
          }
        }
        g.restore();
      }
      block(x, y - h, w + 1, 2, "#eadaaf", "#f8e8c5", "#716864");
      block(x + 1, y - h - 3, w * 0.56, 3, "#d2dbdc", "#8999a0", "#4b5963");
    }
    function building(n, x, y, scale = 1) {
      const l = Math.log2(n);
      g.save();
      g.translate(x, y);
      g.scale(scale, scale);
      oval(8, 1, 38, 14, "#1d301277");
      poly("#26381d55", [-22, 2], [7, -19], [44, -3], [18, 16]);
      if (l < 7) {
        tree(-27, -3, 6 + l * 0.5);
        if (l >= 4) cottage(18, -7, 15, 15, "#269597");
        cottage(
          l >= 4 ? -7 : 0,
          1,
          21 + Math.min(4, l) * 2,
          18 + l * 1.7,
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
      const w = String(n).length * 6.2 + 11;
      g.fillStyle = "#103538ee";
      g.beginPath();
      if (g.roundRect) g.roundRect(-w, 9, 2 * w, 21, 8);
      else g.rect(-w, 9, 2 * w, 21);
      g.fill();
      text(n, 0, 26, 18, l > 8 ? "#ffe76d" : "#fff");
      g.restore();
    }
    const pos = (i) => [
      240 + ((i % 4) - Math.floor(i / 4)) * 58,
      197 + ((i % 4) + Math.floor(i / 4)) * 40,
    ];
    function scene() {
      g.fillStyle = grad(0, 170, "#38557a", "#cf8990", "#ffd592", "#fcb961");
      g.fillRect(0, 0, 480, 170);
      oval(122, 83, 113, 113, sun(122, 83, 113, "#ffe89b", "#ffd58700"));
      oval(122, 83, 21, 21, "#fff7cf");
      for (let i = 0; i < 140; i++) {
        let x = rand() * 480,
          y = rand() * 80;
        oval(x, y, rand() * 54, rand() * 1.6, "#ffebbe26");
      }
      for (let layer = 0; layer < 3; layer++) {
        const points = [[0, 167]];
        for (let x = 0; x <= 485; x += 4)
          points.push([
            x,
            98 +
              layer * 16 +
              14 * Math.sin(x * 0.026 + layer) +
              8 * Math.sin(x * 0.089 + layer) +
              5 * rand(),
          ]);
        poly(["#9b7481", "#755e72", "#464f62"][layer], ...points, [485, 167]);
      }
      for (let i = 0; i < 94; i++) {
        const x = rand() * 480,
          w = 3 + rand() * 15,
          h = rand() * 20 + Math.abs(x - 155) * rand() * 0.11;
        g.fillStyle = grad(159 - h, h, "#424859", "#32394d");
        g.fillRect(x, 159 - h, w, h);
        g.fillStyle = "#dc9268";
        g.fillRect(x, 159 - h, 1.3, h);
        for (let k = 0; k < 4; k++)
          for (let j = 0; j < h / 5; j++)
            if (rand() > 0.73) {
              g.fillStyle = "#ffc268";
              g.fillRect(x + 2 + (k * w) / 5, 162 - h + 5 * j, 1.5, 1.4);
            }
      }
      for (const [x, y] of [
        [47, 137],
        [381, 119],
        [421, 131],
      ]) {
        g.fillStyle = "#343643";
        g.fillRect(x - 15, y, 30, 162 - y);
        oval(x, y, 15, 15, "#265365");
        poly("#245367", [x - 14, y - 6], [x, y - 24], [x + 14, y - 6]);
        line("#e4ae69", 1.5, [x - 15, y], [x + 15, y]);
        for (const side of [-1, 1]) {
          const u = x + side * 20;
          poly(
            "#253246",
            [u - 4, 160],
            [u - 2, y - 23],
            [u, y - 32],
            [u + 2, y - 23],
            [u + 4, 160],
          );
          line("#e5aa68", 2, [u - 3, y - 16], [u + 3, y - 16]);
        }
      }
      for (let i = 0; i < 10; i++) {
        const x = 178 + rand() * 120,
          y = 38 + rand() * 44;
        line("#493847aa", 1.3, [x - 5, y - 2], [x, y], [x + 4, y - 3]);
      }
      g.fillStyle = grad(
        158,
        412,
        "#f8b676",
        "#55818a",
        "#206578",
        "#13495e",
        "#103444",
      );
      g.fillRect(0, 158, 480, 412);
      for (let i = 0; i < 4000; i++) {
        const x = rand() * 480,
          y = 158 + rand() * 376;
        g.fillStyle =
          Math.abs(x - 122) < (y - 138) * rand() * 0.37
            ? "#ffda865e"
            : rand() < 0.5
              ? "#fff5cd29"
              : "#0b314d24";
        g.fillRect(x, y, rand() * 19 + 0.7, 0.3 + rand() * 1.35);
      }
      for (let i = 0; i < 130; i++) {
        let x = rand() * 480;
        oval(x, 157, 2.2, 1, "#ffd686");
        for (let j = 0; j < 5; j++)
          oval(x + rand() * 4, 161 + rand() * 22, 2, 0.55, "#ffc36c88");
      }
      for (const [x, y, k] of [
        [54, 226, 0.91],
        [415, 441, 0.68],
      ]) {
        g.save();
        g.translate(x, y);
        g.scale(k, k);
        oval(0, 5, 23, 5, "#062f4677");
        poly("#774028", [-21, -2], [22, -2], [13, 6], [-13, 6]);
        poly("#fff0bf", [-1, -35], [-1, -3], [-18, -3]);
        poly("#ef9050", [2, -27], [17, -4], [2, -4]);
        g.restore();
      }
      const top = 317;
      for (let i = 0; i < 5; i++)
        diamond(240, top + 23, 237 + i * 3, 166 + i * 3, "#aaf6e429");
      diamond(240, top + 20, 235, 164, "#3f3937");
      for (let side of [-1, 1]) {
        g.save();
        g.transform(side, -0.7, 0, 1, 240, top + 164);
        for (let k = 0; k < 3; k++)
          for (let j = 0; j < 234; j += 13) {
            g.fillStyle = ["#806454", "#5d544e", "#917055", "#655145"][
              Math.floor(rand() * 4)
            ];
            g.fillRect(j, k * 6, 12.4, 5.7);
          }
        g.restore();
      }
      diamond(240, top, 235, 164, "#c6b194");
      for (let i = 0; i < 16; i++) {
        const [x, y] = pos(i);
        diamond(x, y, 57, 39.8, "#795f49");
        diamond(
          x,
          y - 2,
          56,
          39,
          grad(y - 39, 78, "#c1c954", "#76a443", "#4b852e"),
        );
        for (let j = 0; j < 370; j++) {
          const u = rand() - 0.5,
            v = rand() - 0.5;
          g.fillStyle = rand() < 0.48 ? "#ffef7d47" : "#133b213a";
          g.fillRect(
            x + (u - v) * 54,
            y - 2 + (u + v) * 37,
            rand() * 2.7 + 0.4,
            rand() * 1.6 + 0.2,
          );
        }
        line("#f3e19b", 1, [x - 55, y - 2], [x, y - 41], [x + 55, y - 2]);
      }
      for (const s of [-1, 1])
        for (let j = 0; j < 9; j++) {
          const x = 240 + s * (218 - j * 25),
            y = top - 164 + Math.abs(x - 240) * 0.7;
          tree(x, y, 5 + rand() * 6);
          if (j % 2) tree(x + s * 7, y + 3, 4);
        }
    }
    function diamond(x, y, w, h, color) {
      poly(color, [x - w, y], [x, y - h], [x + w, y], [x, y + h]);
    }
    const terrain = document.createElement("canvas");
    terrain.width = c.width;
    terrain.height = c.height;
    scene();
    terrain.getContext("2d").drawImage(c, 0, 0);
    // Reuse each building sprite across frames. Keep labels on the top layer.
    const sprites = new Map();
    function paint(n,x,y,scale) {
      let img = sprites.get(n);
      if (!img) {
        img = document.createElement("canvas");
        img.width = Math.ceil(112*density);
        img.height = Math.ceil(144*density);
        const target = g;
        try {
          g = img.getContext("2d");
          g.scale(density,density);
          building(n,56,116);
        } finally { g = target; }
        sprites.set(n,img);
      }
      g.drawImage(img,x-56*scale,y-116*scale,112*scale,144*scale);
    }
    function draw(s, old = null, p = 1) {
      g.drawImage(terrain, 0, 0, 480, 570);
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
      for (const o of objects) paint(...o);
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
          keepalive: action === "move",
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
      if (!busy) {
        cancelAnimationFrame(frame);
        if (state) draw(state);
        modal(
          "Yangi shahar?",
          "Hozirgi shahar o‘chadi. Rekordingiz saqlanadi.",
          "Yangidan boshlash",
          fresh,
        );
      }
    };
    async function board() {
      modal("Reyting", "Yuklanmoqda…");
      const id = version;
      try {
        if (!(await sync())) throw Error("Shahar saqlanmadi. Qayta urinib ko‘ring.");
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
    // The server supplies the draws. Send only directions, never client scores.
    function preview(old, dir) {
      const cells = Array(16).fill(0), paths = [];
      let gain = 0;
      for (let line = 0; line < 4; line++) {
        const ids = [0,1,2,3].map(i => "LR".includes(dir) ? 4*line+i : 4*i+line);
        if ("RD".includes(dir)) ids.reverse();
        const src = ids.filter(i => old.cells[i]);
        for (const dest of ids) {
          if (!src.length) break;
          const a = src.shift();
          let v = old.cells[a];
          paths.push([a,dest]);
          if (src.length && old.cells[src[0]] === v) {
            paths.push([src.shift(),dest]);
            v *= 2;
            gain += v;
          }
          cells[dest] = v;
        }
      }
      if (cells.every((v,i) => old.cells[i] === v)) return null;
      const [draw,...draws] = old.draws;
      const empty = cells.flatMap((v,i) => v ? [] : [i]);
      const spawn = empty[Math.floor(draw / 10) % empty.length];
      cells[spawn] = draw % 10 === 0 ? 4 : 2;
      const score = old.score + gain;
      const over = cells.every((v,i) => v && v !== cells[i+4] && (i%4 === 3 || v !== cells[i+1]));
      return {...old,cells,score,over,gain,paths,spawn,draws,rev:old.rev+1,best:Math.max(old.best,score)};
    }
    let pending = [], saving = null;
    function sync() {
      if (saving) return saving;
      if (!pending.length) return Promise.resolve(true);
      saving = (async () => {
        while (pending.length) {
          const count = pending.length, expected = state;
          const payload = {rev:expected.rev-count, moves:pending.join("")};
          let s;
          for (let attempt=0; attempt<2; attempt++) {
            try { s = await api("move",payload); break; }
            catch (e) {
              if (attempt) {
                if (active) $("status").textContent = (e.message || "Aloqa uzildi") + " · Saqlash uchun bosing ↻";
                return false;
              }
            }
          }
          if (s.rev !== expected.rev || s.score !== expected.score ||
              s.cells.some((v,i) => v !== expected.cells[i])) {
            pending = [];
            if (active) {
              cancelAnimationFrame(frame);
              closeModal();
              showState(null,s,"open");
              $("status").textContent = "Serverdagi shahar tiklandi";
            }
            return false;
          }
          pending.splice(0,count);
          state.draws = s.draws.slice(pending.length);
          state.best = Math.max(state.best,s.best);
          if (active) $("best").textContent = state.best;
        }
        return true;
      })().finally(() => { saving = null; });
      lastSave = saving;
      return saving;
    }
    function showState(old,s,action) {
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
        busy = !s.draws || s.over ||
          (Math.max(...old.cells) < 2048 && top >= 2048);
        sound(false, !!s.gain);
        const start = performance.now();
        function animate(now) {
          if (!active) return;
          const t =
            settings.motion === false
              ? 1
              : Math.min(1, Math.max(0, (now - start) / 125));
          draw(s, old, t);
          if (t < 1) frame = requestAnimationFrame(animate);
          else finish(old, s);
        }
        frame = requestAnimationFrame(animate);
    }
    async function change(action, dir) {
      if (busy || !active) return;
      busy = true;
      const old = state;
      try {
        if (action === "open") await lastSave;
        if (!(await sync()) || !active) { busy=false; return; }
        const s = await api(action, { dir, rev: old?.rev });
        if (!active) return;
        cancelAnimationFrame(frame);
        showState(old,s,action);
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
      if (!busy && !saving && (!state || pending.length)) change("open");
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
      if (!state.draws) return change("move",d);
      if (!state.draws.length) {
        $("status").textContent = "Saqlanmoqda…";
        busy = true;
        sync().then(ok => {
          busy = false;
          if (ok && active) {
            move(d);
            if (queued && !busy) {
              const next = queued;
              queued = null;
              move(next);
            }
          }
        });
        return;
      }
      const next = preview(state,d);
      if (!next) {
        $("status").textContent = "Boshqa yo‘nalishni tanlang";
        return;
      }
      cancelAnimationFrame(frame);
      pending.push(d);
      showState(state,next,"move");
      sync();
    }
    for (const b of root.querySelectorAll("[data-d]"))
    {
      b.onpointerdown = e => {
        if (e.isPrimary && e.button === 0) move(b.dataset.d);
      };
      b.onclick = e => { if (!e.detail || !window.PointerEvent) move(b.dataset.d); };
    }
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
      sync();
      leaveCity();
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
