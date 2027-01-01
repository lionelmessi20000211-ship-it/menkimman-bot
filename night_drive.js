(() => {
  "use strict";
  const $ = (id) => document.getElementById(id),
    shell = $("arcade"),
    root = $("nd");
  const params = telegramStartParam;
  let group = params.startsWith("ndg_") ? params.slice(4) : "";
  let invite = params.startsWith("ndr_") ? params.slice(4) : "";
  const cars = ["Matiz", "Damas", "Nexia 3", "Gentra", "Tracker"],
    modes = { solo: "Yakka o‘yin", race: "Poyga", survival: "Survival" };
  let ws,
    state,
    nowAt,
    frame,
    phase,
    base = "https://t.me/menkimman1Bot",
    mode = "solo",
    previousHp,
    muted = mkStore.getItem("nd-mute") === "1";
  let ac, engine, volume;
  const localKey =
    "night-drive-v1-" + (tg?.initDataUnsafe?.user?.id || "guest");
  const best = () => Number(mkStore.getItem(localKey)) || 0;
  const icons = {
    oil: "🛢",
    bolt: "⚡",
    fog: "🌫",
    shield: "🛡",
    nitro: "»",
    slow: "◷",
    double: "×2",
    repair: "+",
    slip: "≈",
    safe: "🛡",
    hole: "↓",
    attack: "🛢",
  };
  root.innerHTML = `
<style>
#nd{font:15px/1.35 system-ui,sans-serif;color:#fff}
#nd .buttons{display:flex;gap:6px;align-items:center}
#nd button{margin:4px 0;width:100%;padding:8px 5px;font-size:15px;box-shadow:none;min-width:0;line-height:1.2}
#nd button.chosen,#nd .primary{background:#61f4c6;color:#062134;border-color:#87ffe2}
#nd .buttons button{flex:1}
#nd .item{display:flex;gap:8px;align-items:center;text-align:left;padding:10px;background:#142740;border-radius:12px;margin:5px 0}
#nd .item span{flex:1;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
#nd .item b{color:#70ffdb}
#nd #ndTop{display:flex;align-items:center;justify-content:space-between}
#nd h2{font-size:26px;margin:10px 0}
#nd #mute{width:44px}
#nd .list{max-height:40dvh;overflow:auto}
#nd #asphalt{width:100%;height:auto;display:block;margin:6px auto;border-radius:15px;max-width:min(38vh,390px);max-width:min(38dvh,390px);touch-action:none}
#nd #controls button{font-size:22px;touch-action:none}
#nd #garage{display:block;width:100%;max-height:104px;object-fit:contain}
#nd #tip{color:#ffe584;margin:8px auto}
#nd #shareRace{font-size:14px;word-break:break-all}
#nd .small{color:#a8d8ff;font-size:13px}
#arcade:has(#ndGame:not([hidden])){padding:7px}
</style>
<div id="ndTop"><h2>NIGHT DRIVE</h2><button id="mute" aria-label="Ovoz"></button></div>
<div id="tip" role="status"></div>
<div id="ndHome">
<canvas id="garage" width="600" height="160"></canvas>
<select id="model" aria-label="Mashina">${cars.map((s) => "<option>" + s + "</option>").join("")}</select>
<div id="modesND" class="buttons"><button id="solo">Yakka o‘yin</button><button id="race">Poyga</button><button id="survival">Survival</button></div>
<p id="hint"></p><div id="personal"></div>
<button class="primary" id="launchDrive"></button>
<button id="groupSend">Guruhga yuborish</button>
<button id="ranking">Reyting</button>
<div class="small">Guruhda botga /race yuborish ham mumkin.</div>
</div>
<div id="ndLobby" hidden><h3 id="waiting"></h3><div id="members"></div>
<button id="invite">Do‘stlarni taklif qilish</button><div id="shareRace"></div>
<button id="go" class="primary">Boshlash</button></div>
<div id="ndGame" hidden><canvas id="asphalt" width="600" height="1000"></canvas>
<div class="buttons" id="controls"><button id="left">◀</button><button id="power">—</button><button id="pause">Ⅱ</button><button id="right">▶</button></div></div>
<div id="ndEnd" hidden><h3 id="summary"></h3><div id="podium"></div><button class="primary" id="again">Yana o‘ynash</button></div>
<div id="ndBoard" hidden><h3 id="rankHead"></h3><div class="buttons"><button id="globalRank">Umumiy</button><button id="groupRank">Guruh</button></div><p id="myRank"></p><div id="table" class="list"></div></div>
<button id="leave">← Night Drive</button>`;
  $("driveLoading").hidden = true;
  const road = $("asphalt"),
    g = road.getContext("2d"),
    garage = $("garage").getContext("2d");
  function screen(id) {
    for (const name of ["ndHome", "ndLobby", "ndGame", "ndEnd", "ndBoard"])
      $(name).hidden = name !== id;
    $("leave").hidden = id === "ndHome";
    $("ndTop").hidden = id === "ndGame";
    $("tip").textContent = "";
    shell.scrollTop = 0;
  }
  function disconnect() {
    if (state?.mode === "solo") {
      const score = state.players.find((p) => p.id === state.me)?.score;
      if (score > best()) mkStore.setItem(localKey, String(score));
    }
    if (ws) {
      ws.onmessage = ws.onclose = null;
      ws.close();
      ws = null;
    }
    cancelAnimationFrame(frame);
    state = null;
    phase = "";
    sound(0);
  }
  function home(message = "") {
    disconnect();
    screen("ndHome");
    $("tip").textContent = message;
    $("modesND").hidden = !!invite;
    for (const k of Object.keys(modes))
      $(k).classList.toggle("chosen", mode === k);
    $("hint").textContent = invite
      ? "Mashinani tanlang va do‘stlaringizga qo‘shiling."
      : {
          solo: "3 ta jon. To‘siqlardan qoching, bonuslarni oling va rekord o‘rnating.",
          race: "2–6 kishi. Bir xil yo‘lda eng uzoqqa borgan g‘olib.",
          survival:
            "2–8 kishi. Moy, chaqmoq va tumandan foydalaning. Oxirgi qolgan g‘olib.",
        }[mode];
    $("personal").textContent =
      mode === "solo" && !invite ? "Shu qurilmadagi rekord · " + best() : "";
    $("launchDrive").textContent = invite
      ? "Qo‘shilish"
      : mode === "solo"
        ? "▶ O‘ynash"
        : "Xona yaratish";
    $("groupSend").hidden = !!invite || mode !== "solo";
    $("ranking").hidden = !!invite;
    $("leave").hidden = !invite;
    $("mute").textContent = muted ? "🔇" : "🔊";
    preview();
  }
  function openURL(url) {
    if (tg?.openTelegramLink) tg.openTelegramLink(url);
    else window.open(url, "_blank", "noopener");
  }
  function list(id, items) {
    const node = $(id);
    node.replaceChildren();
    for (const [index, [name, value]] of items.entries()) {
      const row = document.createElement("div");
      row.className = "item";
      const label = document.createElement("span"),
        score = document.createElement("b");
      label.textContent = index + 1 + ". " + name;
      score.textContent = value;
      row.append(label, score);
      node.append(row);
    }
    if (!items.length) node.textContent = "Hali rekord yo‘q";
  }
  function audioStart() {
    if (muted) return;
    try {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        engine = ac.createOscillator();
        volume = ac.createGain();
        volume.gain.value = 0;
        engine.type = "triangle";
        engine.connect(volume);
        volume.connect(ac.destination);
        engine.start();
      }
      ac.resume().catch(() => {});
    } catch {}
  }
  function sound(speed) {
    if (!volume) return;
    const active =
      !muted && speed && !document.hidden && settings.sound && !settings.quiet;
    volume.gain.setTargetAtTime(active ? 0.045 : 0, ac.currentTime, 0.04);
    if (active)
      engine.frequency.setTargetAtTime(45 + speed * 0.48, ac.currentTime, 0.1);
  }
  function crash() {
    if (!ac || muted || !settings.sound || settings.quiet || document.hidden)
      return;
    const src = ac.createBufferSource(),
      buf = ac.createBuffer(1, Math.floor(ac.sampleRate * 0.24), ac.sampleRate),
      a = buf.getChannelData(0);
    for (let i = 0; i < a.length; i++)
      a[i] = (Math.random() - 0.5) * 0.56 * (1 - i / a.length) ** 3;
    src.buffer = buf;
    src.connect(ac.destination);
    src.start();
  }
  function send(cmd) {
    if (ws?.readyState === 1) ws.send(cmd);
  }
  function connect(board = false, local = false) {
    disconnect();
    previousHp = 3;
    if (!initData) {
      home("Telegram botidan oching.");
      return;
    }
    if (board) {
      screen("ndBoard");
      $("rankHead").textContent = modes[mode] + " · Reyting";
      $("table").replaceChildren();
      $("myRank").textContent = "";
      $("groupRank").hidden = !group;
      $("groupRank").classList.toggle("chosen", local);
      $("globalRank").classList.toggle("chosen", !local);
    } else {
      audioStart();
      screen("loading");
    }
    $("tip").textContent = "Ulanmoqda…";
    const socket = (ws = new WebSocket(
      (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/api/drive/ws",
    ));
    socket.onopen = () =>
      socket.send(
        JSON.stringify({
          auth: initData,
          board,
          mode,
          join: board ? "" : invite,
          car: $("model").selectedIndex,
          group: board && !local ? "" : group,
        }),
      );
    socket.onclose = () => {
      if (ws === socket && !["board", "end"].includes(phase))
        home("Aloqa uzildi. Qayta urinib ko‘ring.");
    };
    socket.onmessage = (e) => {
      const s = JSON.parse(e.data);
      if (s.error) {
        invite = "";
        home(s.error);
        return;
      }
      if (s.phase === "info") {
        base = s.base;
        group = s.group || "";
        return;
      }
      if (s.phase === "board") {
        phase = "board";
        $("tip").textContent = "";
        $("myRank").textContent =
          "Rekordingiz · " + s.best + (mode === "solo" ? "" : " m");
        list("table", s.top);
        return;
      }
      const me = s.players.find((p) => p.id === s.me);
      state = s;
      mode = s.mode;
      nowAt = performance.now();
      if (me.hp < previousHp) crash();
      previousHp = me.hp;
      const changed = phase !== s.phase;
      phase = s.phase;
      if (phase === "wait") {
        if (changed) screen("ndLobby");
        $("waiting").textContent =
          modes[mode] +
          " · " +
          s.players.length +
          "/" +
          (mode === "race" ? 6 : 8);
        list(
          "members",
          s.players.map((p) => [p.n, cars[p.c]]),
        );
        $("go").hidden = !s.host;
        $("go").disabled = s.players.length < 2;
        $("tip").textContent = s.host
          ? s.players.length < 2
            ? "Kamida ikki o‘yinchi kerak."
            : "Tayyor bo‘lsangiz, start bering."
          : "Xona egasi start beradi.";
        $("shareRace").textContent = base + "?startapp=ndr_" + s.code;
      } else if (phase === "end") {
        cancelAnimationFrame(frame);
        sound(0);
        invite = "";
        screen("ndEnd");
        if (mode === "solo" && me.score > best())
          mkStore.setItem(localKey, String(me.score));
        $("summary").textContent =
          mode === "solo"
            ? "Natija · " + me.score
            : "G‘olib · " + s.players[0].n;
        list(
          "podium",
          s.players.map((p) => [
            p.n,
            mode === "solo" ? p.score : Math.floor(p.d) + " m",
          ]),
        );
      } else {
        if (changed) {
          screen("ndGame");
          cancelAnimationFrame(frame);
          render();
        }
        $("pause").hidden = mode !== "solo";
        $("pause").textContent = s.pause ? "▶" : "Ⅱ";
        $("power").hidden = mode !== "survival";
        $("power").disabled = !me.item;
        $("power").textContent = icons[me.item] || "—";
        sound(phase === "run" && me.hp && !s.pause ? me.speed : 0);
      }
    };
  }
  for (const key of Object.keys(modes))
    $(key).onclick = () => {
      mode = key;
      home();
    };
  $("model").onchange = preview;
  $("launchDrive").onclick = () => connect();
  $("again").onclick = () => (mode === "solo" ? connect() : home());
  $("leave").onclick = () => {
    invite = "";
    home();
  };
  $("ranking").onclick = () => connect(true, !!group);
  $("globalRank").onclick = () => connect(true);
  $("groupRank").onclick = () => connect(true, true);
  $("groupSend").onclick = () => openURL(base + "?startgroup=drive");
  $("invite").onclick = () =>
    openURL(
      "https://t.me/share/url?url=" +
        encodeURIComponent($("shareRace").textContent) +
        "&text=" +
        encodeURIComponent("Night Drive · " + modes[mode] + " 🏁"),
    );
  $("mute").onclick = () => {
    muted = !muted;
    mkStore.setItem("nd-mute", muted ? "1" : "0");
    home();
  };
  for (const [id, cmd] of Object.entries({
    go: "start",
    left: "L",
    right: "R",
    power: "use",
    pause: "pause",
  }))
    $(id).onclick = () => send(cmd);
  let touch;
  road.onpointerdown = (e) => {
    touch = e.clientX;
    road.setPointerCapture(e.pointerId);
  };
  road.onpointerup = (e) => {
    if (Math.abs(e.clientX - touch) > 20) send(e.clientX > touch ? "R" : "L");
  };
  shell.addEventListener("keydown", (e) => {
    if (
      !e.repeat &&
      !$("ndGame").hidden &&
      ["ArrowLeft", "ArrowRight"].includes(e.key)
    ) {
      e.preventDefault();
      send(e.key === "ArrowLeft" ? "L" : "R");
    }
  });
  shell.addEventListener("close", disconnect);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      sound(0);
      if (mode === "solo" && phase === "run" && !state.pause) send("pause");
    }
  });
  // All artwork is built locally. Cache the five car sprites at display resolution.
  function box(c, x, y, w, h, color, r = 0) {
    c.fillStyle = color;
    if (r && c.roundRect) {
      c.beginPath();
      c.roundRect(x, y, w, h, r);
      c.fill();
    } else c.fillRect(x, y, w, h);
  }
  function label(c, s, x, y, size = 22, color = "#fff", align = "center") {
    c.font = "bold " + size + "px system-ui";
    c.textAlign = align;
    c.fillStyle = color;
    c.fillText(s, x, y);
  }
  function circle(c, x, y, r, color) {
    c.fillStyle = color;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  }
  function sprite(i) {
    const canvas = document.createElement("canvas");
    canvas.width = 168;
    canvas.height = 264;
    const c = canvas.getContext("2d");
    c.scale(2, 2);
    c.translate(42, 66);
    const van = i === 1,
      w = [30, 32, 30, 31, 34][i],
      h = [44, 54, 49, 51, 51][i],
      r = [18, 6, 11, 14, 13][i];
    const paint = ["#4efaba", "#fafbf7", "#bdd5e9", "#8591a8", "#ff4647"][i];
    box(c, -w - 1, -h + 4, 2 * w + 2, 2 * h, "#050b1b80", r);
    for (const side of [-1, 1]) {
      for (const y of [-h + 7, h - 23])
        box(c, side * w - 3, y, 6, 17, "#10172a", 2);
      box(c, side * w - 6, -17, 12, 7, paint, 3);
    }
    box(c, -w, -h, 2 * w, 2 * h, paint, r);
    box(c, -w + 4, -h + 5, 2 * w - 8, 2 * h - 11, "#07152c38", r - 2);
    box(c, -w + 6, -h + 7, 2 * w - 12, 2 * h - 16, paint, r - 3);
    box(
      c,
      -w + 4,
      -h + (van ? 9 : 16),
      2 * w - 8,
      2 * h - (van ? 18 : 30),
      "#0a1e38",
      8,
    );
    box(c, -w + 9, -h + (van ? 12 : 19), 2 * w - 18, 6, "#76b8ce60", 3);
    box(c, -w + 8, van ? -28 : -11, 2 * w - 16, van ? 58 : 30, paint, 6);
    if (van || i === 4)
      for (let j = -1; j <= 1; j++) box(c, 10 * j, -9, 3, 24, "#0002", 2);
    for (const side of [-1, 1]) {
      const x = side * (w - 12);
      box(c, x - 6, -h + 4, 12, 6, "#fffac7", 3);
      box(c, x - 7, h - 10, 14, 7, "#ff1a30", 3);
      if (van) box(c, side * (w - 2) - 2, -26, 4, 59, "#f69720");
    }
    box(c, -10, h - 9, 20, 5, "#f5f7ff", 1);
    return canvas;
  }
  const sprites = cars.map((_, i) => sprite(i));
  function preview() {
    garage.clearRect(0, 0, 600, 160);
    cars.forEach((name, i) => {
      const active = i === $("model").selectedIndex;
      box(garage, 120 * i + 4, 4, 112, 150, active ? "#216054" : "#14253f", 18);
      garage.drawImage(sprites[i], 120 * i + 25, 3, 70, 112);
      label(garage, name, 120 * i + 60, 139, 20, active ? "#7bffcf" : "white");
    });
  }
  $("garage").onclick = (e) => {
    const b = e.target.getBoundingClientRect();
    $("model").selectedIndex = Math.min(
      4,
      Math.floor((5 * (e.clientX - b.left)) / b.width),
    );
    preview();
  };
  const lane = (x) => 140 + 160 * x;
  function drawCar(x, y, model, scale = 1, angle = 0) {
    g.save();
    g.translate(x, y);
    g.rotate(angle);
    g.scale(scale, scale);
    for (const dx of [-17, 17]) {
      g.fillStyle = "#f8eabc22";
      g.beginPath();
      g.moveTo(dx, -35);
      g.lineTo(dx - 19, -104);
      g.lineTo(dx + 19, -104);
      g.fill();
    }
    g.drawImage(sprites[model], -42, -66);
    g.restore();
  }
  function obstacle(x, y, k) {
    if (["van", "car", "truck", "wreck"].includes(k)) {
      drawCar(
        x,
        y,
        k === "van" || k === "truck" ? 1 : 3,
        k === "truck" ? 1.22 : 1,
        k === "wreck" ? 1.06 : 0,
      );
      return;
    }
    if (k === "cone") {
      for (const dx of [-28, 22]) {
        box(g, x + dx - 18, y + 11, 36, 8, "#0a1120", 3);
        g.fillStyle = "#ff7e16";
        g.beginPath();
        g.moveTo(x + dx - 16, y + 11);
        g.lineTo(x + dx, y - 28);
        g.lineTo(x + dx + 16, y + 11);
        g.fill();
        box(g, x + dx - 8, y - 9, 16, 6, "white");
      }
    } else if (k === "train" || k === "barrier") {
      for (const dx of [-40, 40]) {
        box(g, x + dx - 4, y - 25, 8, 52, "#b6c8cc");
        circle(g, x + dx, y - 26, 11, k === "train" ? "#ff3838" : "#ffc033");
      }
      box(g, x - 58, y - 13, 116, 26, "white");
      for (let j = 0; j < 4; j++)
        box(g, x - 58 + j * 30, y - 13, 16, 26, "#f34528");
      if (k === "train") label(g, "⚠", x, y - 23, 36, "#ffdb50");
    } else if (k === "oil" || k === "hole") {
      g.beginPath();
      g.ellipse(x, y, 48, 29, -0.4, 0, 7);
      g.fillStyle = "#050e1c";
      g.fill();
      g.strokeStyle = k === "oil" ? "#ac7cff" : "#8391a3";
      g.lineWidth = 4;
      g.stroke();
      label(g, k === "oil" ? "≈" : "!", x, y + 10, 31);
    } else {
      const color =
        {
          shield: "#48caff",
          repair: "#ff4864",
          double: "#f9af2d",
          nitro: "#ff7729",
        }[k] || "#865ae9";
      circle(g, x, y, 37, color + "45");
      circle(g, x, y, 29, color);
      label(g, icons[k], x, y + 10, 29);
    }
  }
  function render() {
    if (!state || !shell.open) return;
    frame = requestAnimationFrame(render);
    const s = state,
      p = s.players.find((q) => q.id === s.view),
      me = s.players.find((q) => q.id === s.me),
      ts = performance.now();
    const dt =
      s.pause || phase !== "run" ? 0 : Math.min(0.1, (ts - nowAt) / 1000);
    const d = p.d + (dt * p.speed) / 3.6,
      weather = Math.min(5, Math.floor(d / 820));
    const roadColor = [
      "#374457",
      "#52363b",
      "#112239",
      "#0c2034",
      "#273e5a",
      "#455666",
    ][weather];
    const snow = weather === 4,
      rain = weather === 3;
    box(
      g,
      0,
      0,
      600,
      1000,
      snow ? "#cee3fb" : weather === 1 ? "#804831" : "#133535",
    );
    box(g, 54, 0, 492, 1000, roadColor);
    for (const a of [54, 542]) box(g, a, 0, 4, 1000, "#b3c2d9");
    for (let y = ((d * 8) % 160) - 160; y < 1000; y += 160) {
      for (const a of [220, 380]) box(g, a, y, 4, 83, "#dceafa");
      for (const x of [22, 578]) {
        circle(
          g,
          x,
          y,
          30,
          snow ? "#eaf5ff" : weather === 1 ? "#e88621" : "#0c8661",
        );
        circle(
          g,
          x - 4,
          y - 4,
          20,
          snow ? "#fff" : weather === 1 ? "#fdb33c" : "#26a675",
        );
        circle(g, x, y + 80, 22, "#ffe98736");
        circle(g, x, y + 80, 8, "#ffe786");
      }
    }
    const center = mode === "solo" ? 807 : 651;
    for (const [at, items] of s.rows) {
      const gap = at - d,
        y = center - gap * 8;
      for (const [target, k, from] of items) {
        const shift = Math.min(1, Math.max(0, (gap - 25) / 34));
        obstacle(lane(target + (from - target) * shift), y, k);
        if (k === "train" && gap > 42)
          label(g, "⚠", lane(target), 158, 33, "#ffb957");
      }
    }
    for (const [x, at] of s.oil)
      obstacle(lane(x), center - (at - d) * 8, "oil");
    const others = s.players.filter((q) => q.hp && q !== p);
    others.forEach((q, i) => {
      const diff = q.d - p.d,
        offset = diff === 0 ? (q.id > p.id ? 1 : -1) : Math.sign(diff);
      const y =
        center -
        offset * Math.min(offset > 0 ? 438 : 226, 145 + Math.abs(diff) * 6);
      const x = lane(q.x) + ((i % 3) - 1) * 32;
      g.globalAlpha = others.length > 2 ? 0.48 : 0.82;
      drawCar(x, y, q.c, 0.81);
      g.globalAlpha = 1;
      box(g, x - 69, y - 99, 138, 45, "#091225ed", 12);
      label(g, q.n.slice(0, 9), x, y - 79, 18);
      label(g, "♥".repeat(q.hp), x, y - 59, 17, "#ff606d");
    });
    const x = lane(p.x);
    if (p.fx.includes("shield") || p.fx.includes("safe")) {
      circle(g, x, center, 67, "#3fdcff33");
      g.strokeStyle = "#76ffed";
      g.lineWidth = 4;
      g.stroke();
    }
    if (p.fx.includes("nitro"))
      for (const dx of [-17, 17]) box(g, x + dx, center + 42, 6, 64, "#3cefff");
    drawCar(
      x,
      center,
      p.c,
      1.06,
      p.fx.includes("slip")
        ? 0.23 * Math.sin(ts / 60)
        : 0.12 * (p.x - Math.round(p.x)),
    );
    if (mode !== "solo")
      label(g, me.hp ? "Siz" : p.n, x, center - 70, 24, "#76ffca");
    if (rain || snow)
      for (let j = 0; j < 95; j++) {
        const a = (j * 181 + 10 * Math.sin(j + ts / 900)) % 600,
          y = (j * 237 + ts * (snow ? 0.09 : 0.61)) % 1000;
        if (snow) circle(g, a, y, 2.6, "#fff9");
        else box(g, a, y, 1.5, 18, "#82d8ff61");
      }
    if (weather === 5 || p.fx.includes("fog")) {
      const fog = g.createLinearGradient(0, 90, 0, 555);
      fog.addColorStop(0, "#c7dec5db");
      fog.addColorStop(1, "#c7deca00");
      box(g, 0, 90, 600, 465, fog);
    }
    box(g, 0, 0, 600, 109, "#071529e8");
    label(g, "♥".repeat(me.hp), 18, 49, 32, "#ff5365", "left");
    label(
      g,
      mode === "solo"
        ? String(me.score)
        : mode === "survival"
          ? s.players.filter((q) => q.hp).length +
            "/" +
            s.players.length +
            " qoldi"
          : s.players.indexOf(me) + 1 + "/" + s.players.length + " o‘rin",
      300,
      49,
      36,
    );
    label(g, me.speed + " km/h", 580, 45, 23, "white", "right");
    label(
      g,
      mode === "solo"
        ? "Rekord · " + Math.max(best(), me.score)
        : me.hp
          ? Math.floor(me.d) + " m"
          : "Tomosha · " + p.n,
      300,
      88,
      23,
      "#61ffcb",
    );
    label(
      g,
      me.fx.map((k) => icons[k]).join(" "),
      18,
      145,
      28,
      "#ffe84d",
      "left",
    );
    if (phase === "count" || s.pause) {
      box(g, 0, 0, 600, 1000, "#0610268f");
      label(g, s.pause ? "Pauza" : String(s.count), 300, 515, 78);
    }
  }
  window.openDrive = () => home();
})();
