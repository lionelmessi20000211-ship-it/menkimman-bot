(() => {
  "use strict";
  const $ = (id) => document.getElementById(id),
    shell = $("arcade"),
    root = $("nd");
  const params = telegramStartParam;
  let group = params.startsWith("ndg_") ? params.slice(4) : "";
  let invite = params.startsWith("ndr_") ? params.slice(4) : "";
  const cars = ["Matiz", "Damas", "Nexia 3", "Gentra", "Tracker"],
    modes = {
      rush: "Rush 60",
      solo: "Yakka o‘yin",
      race: "Poyga",
      survival: "Survival",
    };
  const single = () => mode === "solo" || mode === "rush";
  let ws,
    state,
    nowAt,
    frame,
    phase,
    base = "https://t.me/menkimman1Bot",
    mode = "solo",
    muted = mkStore.getItem("nd-mute") === "1";
  let ac, engine, volume;
  let accountBest = null,
    lookup = null;
  function getBest() {
    if (lookup) lookup.close();
    $("personal").textContent =
      accountBest === null
        ? "Rekord tekshirilmoqda…"
        : "Akkaunt rekordi · " + accountBest;
    if (!initData) {
      $("personal").textContent = "Telegram orqali oching";
      return;
    }
    const link = (lookup = new WebSocket(
      (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/api/drive/ws",
    ));
    const timeout = setTimeout(() => {
      if (link.readyState < 2) link.close();
    }, 10000);
    link.onopen = () =>
      link.send(JSON.stringify({ board: true, mode, auth: initData }));
    link.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (lookup !== link || data.phase !== "board") return;
      accountBest = data.best;
      if (single() && !invite)
        $("personal").textContent = "Akkaunt rekordi · " + accountBest;
    };
    link.onclose = () => {
      clearTimeout(timeout);
      if (lookup === link && accountBest === null && single() && !invite)
        $("personal").textContent = "Rekord olinmadi";
    };
  }
  const icons = {
    ghost: "◌",
    wave: "◎",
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
#nd #modesND{display:grid;grid-template-columns:1fr 1fr;gap:7px}#nd #modesND button{width:100%;min-height:40px}#nd #rush.chosen{color:#231329;background:linear-gradient(105deg,#ffbe56,#ffe887)}
#nd #asphalt{width:100%;height:auto;display:block;margin:6px auto;border-radius:15px;max-width:min(38vh,390px);max-width:min(38dvh,390px);touch-action:none}
#nd #controls button{font-size:22px;touch-action:none}
#nd #garage{display:block;width:100%;max-height:104px;object-fit:contain}
#nd #tip{color:#ffe584;margin:8px auto}
#nd #shareRace{font-size:14px;word-break:break-all}
#nd .small{color:#a8d8ff;font-size:13px}
#arcade:has(#ndGame:not([hidden])){padding:7px}
#arcade.driving{padding:0!important;border:0!important;max-height:100dvh;max-width:100vw;width:min(100vw,60vh,550px);width:min(100vw,60dvh,550px);border-radius:0;overflow:hidden;background:#051327}
#arcade.driving header,#arcade.driving #tip{display:none!important}
#ndGame{position:relative}
#arcade.driving #asphalt{width:100%;max-width:none;margin:0;border-radius:0}
#nd #controls button,#arcade.driving #leave{position:absolute;z-index:2;padding:0;display:grid;place-items:center;background:#cadcf41c;border:2px solid #dcecff85;border-radius:50%;color:white;min-height:0;width:17%;aspect-ratio:1;bottom:max(3.5%,env(safe-area-inset-bottom));margin:0;touch-action:none;box-shadow:inset 0 0 16px #759fd22a}
#nd #controls button:active{background:#19c3ff66;transform:scale(.94)}
#nd #left{left:6%}#nd #right{right:6%}
#nd #left:after,#nd #right:after{content:'';width:24%;height:24%;border:solid white;border-width:0 0 6px 6px;transform:translateX(17%) rotate(45deg);border-radius:3px}
#nd #right:after{transform:translateX(-17%) rotate(225deg)}
#nd #controls #pause{right:4%;top:2%;bottom:auto;width:max(10%,40px);border:0;border-radius:22%;background:linear-gradient(#12b6ff,#007fe4)}
#nd #controls #power{left:42%;background:#6925abb0;width:16%}
#arcade.driving #leave{left:39%;width:22%;height:38px;bottom:4%;font-size:13px;border-radius:20px;border-width:1px;background:#061629a8}
#arcade.driving.surv #leave{bottom:auto;top:2%;left:auto;right:3%}
#arcade.driving #asphalt{height:min(100vh,200vw,1000px);height:min(100dvh,200vw,1000px)}
#arcade.driving::backdrop{background:#020817}
#arcade.driving.solo4 #leave{top:10%;bottom:auto;right:2%;left:auto;width:18%;height:32px}
#arcade.driving.solo4 #controls #power{font-size:13px;bottom:3%;width:21%;left:39.5%;background:#056552ed}
#arcade.driving.solo4 #controls #power:disabled{opacity:.55;background:#0c2344}
</style>
<div id="ndTop"><h2>NIGHT DRIVE</h2><button id="mute" aria-label="Ovoz"></button></div>
<div id="tip" role="status"></div>
<div id="ndHome">
<canvas id="garage" width="600" height="160"></canvas>
<select id="model" aria-label="Mashina">${cars.map((s) => "<option>" + s + "</option>").join("")}</select>
<div id="modesND" class="buttons"><button id="solo">Yakka o‘yin</button><button id="rush">Rush 60</button><button id="race">Poyga</button><button id="survival">Survival</button></div>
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
<div class="buttons" id="controls"><button id="left" aria-label="Chapga"></button><button id="power">—</button><button id="pause" aria-label="Pauza yoki davom etish">Ⅱ</button><button id="right" aria-label="O‘ngga"></button></div></div>
<div id="ndEnd" hidden><h3 id="summary"></h3><div id="podium"></div><button class="primary" id="again">Yana o‘ynash</button></div>
<div id="ndBoard" hidden><h3 id="rankHead"></h3><div class="buttons"><button id="globalRank">Umumiy</button><button id="groupRank">Guruh</button></div><p id="myRank"></p><div id="table" class="list"></div></div>
<button id="leave">← Night Drive</button>`;
  $("driveLoading").hidden = true;
  const road = $("asphalt"),
    g = road.getContext("2d", { alpha: false }),
    garage = $("garage").getContext("2d");
  // Keep world coordinates unchanged while limiting fill cost on phones.
  const small = innerWidth <= 480 || navigator.deviceMemory <= 4;
  if (small) {
    road.width = 432;
    road.height = 720;
    g.scale(0.72, 0.72);
  }
  let record = 0;
  function screen(id) {
    if (id === "ndGame") record = accountBest ?? 0;
    shell.classList.toggle("driving", id === "ndGame");
    shell.classList.toggle("solo4", !!solo?.challenge);
    shell.classList.toggle("surv", mode === "survival");
    $("leave").textContent = id === "ndGame" ? "Chiqish" : "← Night Drive";
    for (const name of ["ndHome", "ndLobby", "ndGame", "ndEnd", "ndBoard"])
      $(name).hidden = name !== id;
    $("leave").hidden = id === "ndHome";
    $("ndTop").hidden = id === "ndGame";
    $("tip").textContent = "";
    shell.scrollTop = 0;
  }
  let connectionTimer;
  let retryTimer,
    retryUntil = 0;
  function reconnect(code) {
    disconnect();
    if (!retryUntil) retryUntil = Date.now() + 55000;
    if (Date.now() >= retryUntil)
      return home("Ulanish tiklanmadi. Akkaunt rekordini tekshiring.");
    screen("loading");
    $("tip").textContent = "Aloqa uzildi. Poyga tiklanmoqda…";
    retryTimer = setTimeout(() => {
      if (!shell.open) return;
      if (navigator.onLine === false) reconnect(code);
      else connect(false, false, code);
    }, 1300);
  }
  function disconnect() {
    clearTimeout(retryTimer);
    clearTimeout(connectionTimer);
    const leaving = solo && !solo.done;
    stopLocal();
    if (leaving && ws?.readyState === 1) ws.send("leave");
    if (lookup) {
      lookup.close();
      lookup = null;
    }
    if (ws) {
      ws.onopen = ws.onmessage = ws.onclose = null;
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
    retryUntil = 0;
    screen("ndHome");
    $("tip").textContent = message;
    $("modesND").hidden = !!invite;
    for (const k of Object.keys(modes))
      $(k).classList.toggle("chosen", mode === k);
    $("hint").textContent = invite
      ? "Mashinani tanlang va do‘stlaringizga qo‘shiling."
      : {
          rush: "60 soniya · To‘qnashuv −3 s. Tanga yig‘ing, qalqon va sekinlatish avtomatik ishlaydi. Yo‘lning chap yoki o‘ng tomonini bosing.",
          solo: "Bonusni oling va pastdagi tugma bilan ishlating. Ikkinchi bonus zaxirada saqlanadi.",
          race: "2–6 kishi. Bir xil yo‘lda eng uzoqqa borgan g‘olib.",
          survival:
            "2–8 kishi. Moy, chaqmoq va tumandan foydalaning. Oxirgi qolgan g‘olib.",
        }[mode];
    if (single() && !invite) getBest();
    else $("personal").textContent = "";
    $("launchDrive").textContent = invite
      ? "Qo‘shilish"
      : single()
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
  let rainGain, roadGain, noise, master;
  function audible() {
    return (
      settings.volume !== 0 &&
      !muted &&
      !document.hidden &&
      settings.sound &&
      !settings.quiet
    );
  }
  function audioStart() {
    if (muted) return;
    try {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        master = ac.createGain();
        const limiter = ac.createDynamicsCompressor();
        master.connect(limiter);
        limiter.connect(ac.destination);
        master.gain.value = Math.min(1, (settings.volume ?? 50) / 50);
        noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate);
        const a = noise.getChannelData(0);
        for (let i = 0; i < a.length; i++) a[i] = 2 * Math.random() - 1;
        volume = ac.createGain();
        volume.gain.value = 0;
        volume.connect(master);
        engine = [1, 2, 3, 4.02, 6].map((k, i) => {
          const osc = ac.createOscillator(),
            gain = ac.createGain();
          gain.gain.value = [0.48, 0.32, 0.16, 0.09, 0.05][i];
          osc.connect(gain);
          gain.connect(volume);
          osc.start();
          return { osc, k };
        });
        rainGain = hiss(3800, 0, 0);
        roadGain = hiss(580, 0, 0);
      }
      ac.resume().catch(() => {});
    } catch {
      master = null;
    }
  }
  function hiss(freq, level, duration) {
    const src = ac.createBufferSource(),
      filter = ac.createBiquadFilter(),
      v = ac.createGain(),
      t = ac.currentTime;
    src.buffer = noise;
    src.loop = !duration;
    filter.type = "bandpass";
    filter.frequency.value = freq;
    filter.Q.value = 0.68;
    src.connect(filter);
    filter.connect(v);
    v.connect(master);
    v.gain.value = level;
    if (duration) {
      v.gain.setValueAtTime(level, t);
      v.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    }
    src.start();
    if (duration) src.stop(t + duration);
    return v.gain;
  }
  function tone(a, b, d, v) {
    const osc = ac.createOscillator(),
      gain = ac.createGain(),
      t = ac.currentTime;
    osc.frequency.setValueAtTime(a, t);
    osc.frequency.exponentialRampToValueAtTime(b, t + d);
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.linearRampToValueAtTime(v, t + 0.009);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + d);
    osc.connect(gain);
    gain.connect(master);
    osc.start();
    osc.stop(t + d);
  }
  const climates = [3, 0, 1, 2, 4, 5];
  function climate(d) {
    return climates[Math.min(5, Math.floor(d / 820))];
  }
  let lastSound;
  function sound(speed) {
    if (!master) return;
    const live = audible() && speed > 0,
      t = ac.currentTime;
    const p = state?.players.find((q) => q.id === state.me);
    const key = live ? speed + ":" + p.c + ":" + climate(p.d) : "off";
    if (lastSound === key) return;
    lastSound = key;
    volume.gain.setTargetAtTime(live ? 0.14 : 0, t, 0.045);
    rainGain.setTargetAtTime(live && climate(p.d) === 3 ? 0.055 : 0, t, 0.06);
    roadGain.setTargetAtTime(live ? 0.018 + speed * 0.00018 : 0, t, 0.06);
    if (live)
      for (const { osc, k } of engine)
        osc.frequency.setTargetAtTime(
          k * (38 + p.c * 2 + speed * 0.19 + (speed % 52) * 0.63),
          t,
          0.16,
        );
  }
  function cues(old, s, me) {
    if (!master || !audible() || s.pause) return;
    if (s.phase === "count" && old?.count !== s.count)
      tone(540, 530, 0.13, 0.1);
    if (s.phase === "run" && old?.phase === "count")
      tone(930, 1050, 0.32, 0.13);
    const prev = old?.players.find((p) => p.id === s.me);
    if (!prev || !prev.hp) return;
    if (me.hp < prev.hp) {
      tone(144, 32, 0.43, 0.3);
      hiss(880, 0.47, 0.46);
    } else if (me.fx.includes("slip") && !prev.fx.includes("slip"))
      hiss(1650, 0.23, 0.5);
    else if (
      me.hp > prev.hp ||
      (me.item && me.item !== prev.item) ||
      me.fx.some(
        (k) =>
          ["nitro", "slow", "double", "shield"].includes(k) &&
          !prev.fx.includes(k),
      )
    ) {
      tone(710, 1380, 0.24, 0.11);
      if (me.fx.includes("nitro")) hiss(1140, 0.2, 0.7);
    } else if (me.x !== prev.x && Number.isInteger(prev.x))
      hiss(2200, 0.085, 0.23);
  }
  // Fixed 50 ms steps match Match.advance. Render and steer without waiting for a round trip.
  let solo = null,
    course = [],
    localTimer = 0;
  function flush() {
    if (solo?.batch && ws?.readyState === 1) {
      ws.send(solo.batch);
      solo.batch = "";
    }
  }
  function stopLocal() {
    clearInterval(localTimer);
    flush();
    solo = null;
    course = [];
  }
  function localInput(cmd) {
    if (!solo || solo.done) return;
    if (cmd === "use" && !solo.pause && solo.item) {
      solo.use = true;
      return;
    }
    if (cmd === "pause") {
      if (solo.pause) audioStart();
      solo.pause = !solo.pause;
      solo.time = performance.now();
      flush();
      display({ ...state, pause: solo.pause });
    } else if (!solo.pause && !solo.fx.slip && (cmd === "L" || cmd === "R")) {
      solo.goal = Math.max(0, Math.min(3, solo.goal + (cmd === "R" ? 1 : -1)));
    }
  }
  function startLocal(initial) {
    accountBest = initial.best ?? accountBest;
    solo = {
      challenge: true,
      penalty: 0,
      coins: 0,
      reserve: "",
      rival: initial.rival,
      beat: 0,
      held: "",
      item: "",
      combo: 0,
      life: 0,
      time: performance.now() + 950,
      steps: 0,
      lane: 1,
      goal: 1,
      x: 1,
      d: 0,
      points: 0,
      hp: 3,
      fx: {},
      batch: "",
      pause: false,
    };
    retryUntil = 0;
    if (initial.checkpoint) {
      Object.assign(solo, initial.checkpoint);
      solo.pause = true;
      solo.time = performance.now();
      display({ ...initial, phase: "run", pause: true });
    } else display({ ...initial, phase: "count", count: 1 });
    localTimer = setInterval(pump, 25);
  }
  function pump() {
    const a = solo,
      now = performance.now();
    if (!a || a.done) return;
    if (!course.length && !a.done) {
      if (!a.stalled) {
        a.stalled = now;
        sound(0);
      }
      if (now - a.stalled > 6000 && ws && ws.readyState === 1) ws.close();
    } else a.stalled = 0;
    if (a.pause || document.hidden || !course.length) {
      a.time = now;
      if (now - (a.ping || 0) > 12000 && ws?.readyState === 1) {
        ws.send("hold");
        a.ping = now;
      }
      return;
    }
    if (now - a.time < 50) return;
    if (now - a.time > 250) a.time = now - 50;
    while (now - a.time >= 50 && course.length && !a.done) {
      a.time += 50;
      advanceSolo(a);
    }
    const player = {
      ...state.players[0],
      hp: a.hp,
      d: a.d,
      x: a.x,
      speed: Math.floor(a.speed),
      item: a.item,
      score: Math.floor(a.points),
      fx: Object.keys(a.fx),
    };
    display({
      ...state,
      phase: "run",
      pause: a.done,
      players: [player],
      rows: course.slice(0, 4),
    });
    alerts(a);
    if (a.batch.length >= 10 || a.done) flush();
    if (a.done) {
      sound(0);
      connectionTimer = setTimeout(() => {
        if (solo === a)
          home("Natija serverdan tasdiqlanmadi. Internetni tekshiring.");
      }, 12000);
    }
  }
  function advanceSolo(a) {
    const t = a.fx;
    if (!t.slip) a.lane += Math.sign(a.goal - a.lane);
    const power = { nitro: 5, shield: 30, slow: 8, ghost: 7, wave: 3 };
    const use = a.use && a.item;
    a.batch += a.lane + (use ? 4 : 0);
    a.use = false;
    for (const k in t) {
      if (t[k] > 0.05) t[k] -= 0.05;
      else delete t[k];
    }
    if (use) {
      t[a.item] = power[a.item];
      a.item = a.reserve;
      a.reserve = "";
    }
    let v = Math.min(170, 116 + Math.floor(a.d / 180) * 9);
    if (t.nitro) v *= 1.28;
    if (t.slow || t.hole || t.slip) v *= 0.56;
    a.speed = v;
    a.x += Math.max(-0.29, Math.min(0.29, a.lane - a.x));
    const delta = (v / 3.6) * 0.05;
    a.d += delta;
    a.points += delta * (t.double ? 4 : 2);
    a.steps++;
    const cycle = a.steps % 1200;
    a.tunnel = cycle >= 700 && cycle < 910;
    function notice(text) {
      a.note = text;
      a.until = a.steps + 46;
    }
    if (a.d >= course[0][0]) {
      const [at, items] = course.shift();
      if (t.wave) a.cleared = at;
      let near = false,
        crash = false;
      for (const [x, k] of items) {
        const gap = Math.abs(a.x - x);
        if (mode === "rush" && ["coin", "shield", "slow"].includes(k)) {
          if (gap < 0.48) {
            a.picked = [at, x];
            if (k === "coin") {
              const bonus = 30 + 10 * Math.min(5, ++a.coins);
              a.points += bonus;
              notice("Tanga ×" + a.coins + "   +" + bonus);
            } else {
              t[k] = k === "slow" ? 5 : 60;
              notice(k === "slow" ? "Sekinlatish · 5 s" : "Qalqon yoqildi");
            }
          } else if (k === "coin") a.coins = 0;
          continue;
        }
        if (k in power || k === "repair") {
          if (gap < 0.48) {
            if (k === "repair") a.hp = Math.min(3, a.hp + 1);
            else if (!a.item) a.item = k;
            else if (!a.reserve) {
              a.reserve = k;
              notice("Zaxiraga olindi");
            } else {
              notice("Bonus joylari to‘la");
              continue;
            }
            a.picked = [at, x];
          }
          continue;
        }
        if (gap < 0.48) {
          crash = true;
          if (t.wave) break;
          if (t.ghost) break;
          a.combo = 0;
          if (mode === "rush") {
            if (!t.safe) {
              if (t.shield) {
                delete t.shield;
                notice("Qalqon asradi!");
              } else {
                a.penalty = Math.min(1200-a.steps,a.penalty+60);
                a.coins = 0;
                notice("To‘qnashuv  −3 s");
              }
              t.safe = 1.5;
            }
            break;
          }
          if (k === "hole" || k === "oil") {
            if (t.shield) delete t.shield;
            else t[k === "hole" ? "hole" : "slip"] = 0.55;
          } else if (!t.safe) {
            if (t.shield) {
              delete t.shield;
              t.safe = 1;
            } else {
              a.hp--;
              t.safe = 2;
            }
          }
          break;
        }
        if (
          gap < (mode === "rush" ? 0.95 : 0.8) &&
          ["car", "van", "truck", "brake", "oncoming"].includes(k)
        )
          near = true;
      }
      if (!crash && near && !t.wave && !t.ghost) {
        a.combo = Math.min(4, a.combo + 1);
        const mult = [1, 2, 3, 5, 10][a.combo];
        a.points += 15 * mult;
        notice("Yaqin o‘tish ×" + mult + "   +" + 15 * mult);
      }
    }
    if (a.hp === 1 && !a.rescued) {
      if (++a.life >= 240) {
        a.hp = 2;
        a.rescued = true;
        notice("Jon tiklandi!  +1 ♥");
      }
    } else a.life = 0;
    a.done =
      mode === "rush"
        ? a.steps + a.penalty >= 1200
        : a.hp === 0 || a.steps >= 18000;
  }
  function send(cmd) {
    if (solo) return localInput(cmd);
    if (ws?.readyState === 1) ws.send(cmd);
  }
  function connect(board = false, local = false, resume = "") {
    disconnect();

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
    $("tip").textContent = resume ? "Poyga tiklanmoqda…" : "Ulanmoqda…";
    const socket = (ws = new WebSocket(
      (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/api/drive/ws",
    ));
    connectionTimer = setTimeout(() => {
      if (ws === socket)
        resume
          ? reconnect(resume)
          : home("Server javob bermadi. Qayta urinib ko‘ring.");
    }, 15000);
    socket.onopen = () =>
      socket.send(
        JSON.stringify({
          auth: initData,
          local: true,
          resume,
          version: 6,
          board,
          mode,
          join: board ? "" : invite,
          car: $("model").selectedIndex,
          group: board && !local ? "" : group,
        }),
      );
    socket.onclose = () => {
      if (ws !== socket || ["board", "end"].includes(phase)) return;
      if (solo && !solo.done && state?.code) return reconnect(state.code);
      if (resume && !solo) return reconnect(resume);
      home(
        solo?.done
          ? "Natija tasdiqlanmadi. Reytingni tekshiring."
          : "Aloqa uzildi. Qayta urinib ko‘ring.",
      );
    };
    socket.onmessage = (e) => {
      const s = JSON.parse(e.data);
      if (s.retry && resume) return reconnect(resume);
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
      if (s.phase !== "track") clearTimeout(connectionTimer);
      if (s.phase === "board") {
        phase = "board";
        $("tip").textContent = "";
        $("myRank").textContent =
          "Rekordingiz · " + s.best + (single() ? "" : " m");
        list("table", s.top);
        return;
      }
      if (s.phase === "track") {
        course.push(...s.rows);
        return;
      }
      if (s.local) {
        if (s.version !== 6) {
          home("Serverni yangilang va o‘yinni qayta oching.");
          return;
        }
        startLocal(s);
        return;
      }
      if (s.expired) {
        invite = "";
        return home("Kutish vaqti tugadi. Yangi xona oching.");
      }
      if (s.phase === "end") stopLocal();
      display(s);
    };
  }
  // The server and local simulation discard rows at impact. Keep a separate
  // bounded visual history until the rearmost sprite is clear of the viewport.
  const visualRows = new Map();
  let camera;
  const scaleY = 6.6;
  function syncRoad(s) {
    const p = s.players.find((q) => q.id === s.view);
    if (!p) return;
    if (camera !== s.view || phase !== s.phase) visualRows.clear();
    // Suppress collected multiplayer pickups, leaving adjacent traffic intact.
    if (!solo && camera === s.view && phase === s.phase) {
      const prev = state?.players.find((q) => q.id === p.id);
      if (prev && p.d >= prev.d)
        for (const [at, items] of visualRows) {
          if (at > prev.d && at <= p.d) {
            const x =
              prev.x + ((p.x - prev.x) * (at - prev.d)) / (p.d - prev.d);
            visualRows.set(
              at,
              items.filter(
                ([lane, k]) =>
                  Math.abs(lane - x) >= 0.48 ||
                  !(
                    names[k] ||
                    ["repair", "attack", "bolt", "fog", "double"].includes(k)
                  ),
              ),
            );
          }
        }
    }
    camera = s.view;
    for (const row of s.rows)
      if (!visualRows.has(row[0])) visualRows.set(row[0], row[1]);
    for (const at of visualRows.keys())
      if (at < p.d - 95 || at > p.d + 220) visualRows.delete(at);
    if (solo?.cleared) {
      const at = solo.cleared;
      if (visualRows.has(at))
        visualRows.set(
          at,
          visualRows.get(at).filter(([, k]) => names[k] || k === "repair"),
        );
      solo.cleared = null;
    }
    if (solo?.picked) {
      const [at, x] = solo.picked;
      const items = visualRows.get(at);
      if (items)
        visualRows.set(
          at,
          items.filter(
            ([lane, k]) =>
              lane !== x || (!names[k] && k !== "repair" && k !== "coin"),
          ),
        );
      solo.picked = null;
    }
  }
  function display(s) {
    syncRoad(s);
    const me = s.players.find((p) => p.id === s.me);
    const controlsChanged =
      phase !== s.phase ||
      s.pause !== state?.pause ||
      me.item !== state?.players.find((q) => q.id === s.me)?.item;
    cues(state, s, me);
    state = s;
    mode = s.mode;
    nowAt = performance.now();

    const changed = phase !== s.phase;
    phase = s.phase;
    if (phase === "wait") {
      if (changed) {
        cancelAnimationFrame(frame);
        sound(0);
        screen("ndLobby");
      }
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
      if (s.saved === false && me.d > 0)
        $("tip").textContent = "Natijani saqlab bo‘lmadi.";
      if (single() && s.saved !== false)
        accountBest = Math.max(accountBest ?? 0, me.score);
      $("summary").textContent = single()
        ? (s.saved !== false && me.score > record
            ? "Yangi rekord! · "
            : "Natija · ") + me.score
        : "G‘olib · " + s.players[0].n;
      list(
        "podium",
        s.players.map((p) => [
          p.n,
          single() ? p.score : Math.floor(p.d) + " m",
        ]),
      );
    } else {
      if (changed) {
        pausedFrame = false;
        viewId = null;
        lastTime = 0;
        screen("ndGame");
        cancelAnimationFrame(frame);
        render();
      }
      if (controlsChanged) {
        $("pause").hidden = !single();
        $("pause").textContent = s.pause ? "▶" : "Ⅱ";
        $("power").hidden =
          mode === "rush" || (mode !== "survival" && !solo?.challenge);
        $("power").disabled = !me.item;
        $("power").textContent = solo?.challenge
          ? names[me.item] || "Bonus"
          : icons[me.item] || "—";
      }
      sound(phase === "run" && me.hp && !s.pause ? me.speed : 0);
    }
  }
  for (const key of Object.keys(modes))
    $(key).onclick = () => {
      if (mode !== key) accountBest = null;
      mode = key;
      home();
    };
  $("model").onchange = preview;
  $("launchDrive").onclick = () => connect();
  $("again").onclick = () => (single() ? connect() : home());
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
  })) {
    const btn = $(id);
    if (id === "left" || id === "right") {
      btn.onpointerdown = (e) => {
        if (e.button === 0) {
          e.preventDefault();
          send(cmd);
        }
      };
      btn.onclick = (e) => {
        if (e.detail === 0) send(cmd);
      };
    } else btn.onclick = () => send(cmd);
  }
  let touch = null;
  road.onpointercancel = () => {
    touch = null;
  };
  road.onpointerdown = (e) => {
    if (!e.isPrimary) return;
    touch = { x: e.clientX, y: e.clientY, id: e.pointerId };
    road.setPointerCapture(e.pointerId);
  };
  road.onpointerup = (e) => {
    if (!touch || touch.id !== e.pointerId) return;
    const dx = e.clientX - touch.x,
      dy = e.clientY - touch.y;
    touch = null;
    if (Math.abs(dx) > 20 && Math.abs(dx) > Math.abs(dy))
      send(dx > 0 ? "R" : "L");
    else if (Math.hypot(dx, dy) < 15) {
      const rect = road.getBoundingClientRect();
      send(e.clientX < rect.left + rect.width / 2 ? "L" : "R");
    }
  };
  document.addEventListener("keydown", (e) => {
    if (!shell.open || $("nd").hidden) return;
    if (
      !e.repeat &&
      !$("ndGame").hidden &&
      ["ArrowLeft", "ArrowRight", "a", "d", "A", "D"].includes(e.key)
    ) {
      e.preventDefault();
      send(e.key === "ArrowLeft" || e.key.toLowerCase() === "a" ? "L" : "R");
    }
  });
  shell.addEventListener("close", disconnect);
  shell.addEventListener("clubexit", disconnect);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      sound(0);
      if (solo && !solo.pause && !solo.done) send("pause");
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
  function grad(c, x, y, X, Y, ...colors) {
    const f = c.createLinearGradient(x, y, X, Y);
    colors.forEach((v, i) => f.addColorStop(i / (colors.length - 1), v));
    return f;
  }
  function halo(c, x, y, r, color) {
    const f = c.createRadialGradient(x, y, 0, x, y, r);
    f.addColorStop(0, color);
    f.addColorStop(1, color.slice(0, 7) + "00");
    circle(c, x, y, r, f);
  }
  function sprite(i) {
    const canvas = document.createElement("canvas");
    canvas.width = 168;
    canvas.height = 264;
    const c = canvas.getContext("2d"),
      van = i === 1;
    c.scale(2, 2);
    c.translate(42, 64);
    c.scale([0.93, 1, 0.96, 0.99, 1.04][i], [0.89, 1.07, 0.98, 1, 1][i]);
    const [lo, mid, hi] = [
      ["#006456", "#10d89d", "#7affd0"],
      ["#717f92", "#d9e0ea", "#fff"],
      ["#465975", "#a1b9d3", "#ecfaff"],
      ["#15263a", "#50657f", "#a6b5c9"],
      ["#86152a", "#ec222c", "#ff8974"],
    ][i];
    const paint = grad(c, -32, 0, 32, 0, lo, mid, hi, mid, mid, hi, mid, lo);
    const glass = grad(
      c,
      -25,
      -29,
      17,
      29,
      "#416080",
      "#050f23",
      "#182d47",
      "#050e21",
      "#384d63",
    );
    function path(d, color, line, width = 0.8) {
      let p = new Path2D(d);
      c.fillStyle = color;
      c.fill(p);
      if (line) {
        c.strokeStyle = line;
        c.lineWidth = width;
        c.stroke(p);
      }
    }
    c.shadowColor = "#000c";
    c.shadowBlur = 10;
    c.shadowOffsetY = 10;
    box(c, -31, -51, 62, 107, "#020815", 13);
    c.shadowBlur = c.shadowOffsetY = 0;
    for (const side of [-1, 1]) {
      for (const y of [-38, 22]) box(c, side * 31 - 2, y, 5, 22, "#050a11", 2);
      box(c, side * 33 - 6, -21, 12, 7, "#061425", 3);
      box(c, side * 34 - 5, -21, 10, 5, paint, 3);
    }
    const body = van
      ? "M-31 -46Q-30 -54 -19 -54L19 -54Q30 -54 31 -46L31 45Q31 53 20 53H-20Q-31 53 -31 45Z"
      : "M-31 -28 Q-32 -50 -18 -52 Q0 -56 18 -52 Q32 -50 31 -28 L32 29 Q33 50 22 52 Q0 57 -22 52 Q-33 50 -32 29Z";
    path(body, paint, "#040e21", 1.3);
    path(
      body,
      grad(
        c,
        0,
        -54,
        0,
        54,
        "#ffffff4a",
        "#00000000",
        "#ffffff09",
        "#00000000",
        "#030c244a",
      ),
      "#ffffff77",
    );
    c.save();
    if (van) c.translate(0, -10);
    path(
      "M-27 -13L-25 -26Q-23 -34 0 -34Q23 -34 25 -26L27 -13Q0 -19 -27 -13",
      glass,
      lo,
    );
    path("M-24 -25Q-21 -34 12 -32L-9 -28L-22 -19Z", "#badcff33");
    c.restore();
    for (let s of [-1, 1]) {
      c.save();
      c.scale(s, 1);
      path("M29 -12L29 26L23 18L24 -8Z", glass, lo);
      box(c, 23, 3, 6, 2, mid);
      path("M26 -42L22 -47L18 -48L21 -44L28 -37Z", "#ffffdf", "#fefbcf");
      box(c, 29, -5, 1, 24, "#ffffff9a");
      c.restore();
    }
    box(c, -22, van ? -26 : -14, 44, van ? 49 : 33, paint, 6);
    if (van)
      for (let j = -16; j <= 16; j += 8) box(c, j, -21, 1, 39, "#73839677");
    path("M-22 19Q0 16 22 19L25 33Q0 38 -25 33Z", glass, lo);
    path("M-29 44 Q0 50 29 44 L27 49 Q0 56 -27 49Z", mid, lo);
    box(c, -9, 42, 18, 4, "#ebeff5", 1);
    box(c, -7, 43, 14, 1, "#475670");
    box(c, -3, 38, 6, 2, "#e3ecf3", 1);
    for (let s of [-1, 1]) {
      c.save();
      c.scale(s, 1);
      halo(c, 24, 40, 13, "#ff190099");
      path("M15 40L29 35L28 44L18 45Z", "#ff2113", "#8b031a");
      box(c, 19, 40, 8, 2, "#ffb536", 1);
      c.restore();
    }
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
  const lane = (x) => 120 + 120 * x;
  let seed = 121;
  function rnd() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }
  function texture(w, h, draw) {
    const el = document.createElement("canvas");
    el.width = w;
    el.height = h;
    draw(el.getContext("2d"));
    return el;
  }
  function reflection(c, x, y, h, rgb, w = 18) {
    c.save();
    c.translate(x, y);
    c.scale(w, h);
    const f = c.createRadialGradient(0, 0.22, 0, 0, 0.22, 0.78);
    f.addColorStop(0, "rgba(" + rgb + ",.43)");
    f.addColorStop(1, "rgba(" + rgb + ",0)");
    box(c, -1, 0, 2, 1, f);
    c.restore();
    for (let j = 0; j < 90; j++) {
      const t = rnd();
      box(
        c,
        x + (rnd() - 0.5) * w * (0.35 + t) - 3,
        y + h * t,
        1 + rnd() * 9,
        0.35 + rnd(),
        "rgba(" + rgb + "," + rnd() * 0.84 * (1 - t) + ")",
      );
    }
  }
  const tail = texture(52, 83, (c) => reflection(c, 26, 0, 83, "255,45,21"));
  const beams = texture(144, 152, (c) => {
    for (const s of [-1, 1]) {
      c.save();
      c.translate(72 + s * 21, 145);
      c.rotate(s * 0.135);
      for (let j = 0; j < 14; j++) {
        c.fillStyle = grad(
          c,
          0,
          0,
          0,
          -135,
          "#fff8b125",
          "#ffe29607",
          "#fffabe00",
        );
        c.beginPath();
        c.moveTo(-5, 0);
        c.lineTo(-10 - j * 2.5, -135);
        c.lineTo(10 + j * 2.5, -135);
        c.lineTo(5, 0);
        c.fill();
      }
      halo(c, 0, -3, 16, "#fffab9fa");
      c.restore();
    }
  });
  const scenery = texture(144, 370, (c) => {
    box(
      c,
      21,
      29,
      7,
      103,
      grad(c, 21, 0, 28, 0, "#000512", "#465666", "#030812"),
      3,
    );
    box(c, 18, 117, 13, 10, "#020916", 4);
    halo(c, 42, 44, 72, "#ffbb354f");
    reflection(c, 44, 51, 100, "255,193,68", 28);
    reflection(c, 83, 55, 75, "255,203,93", 14);
    halo(c, 43, 40, 38, "#ffd869cc");
    circle(c, 43, 39, 11, "#fffcce");
    box(c, 21, 25, 37, 12, grad(c, 0, 25, 0, 37, "#354356", "#000818"), 8);
    box(
      c,
      12,
      243,
      15,
      64,
      grad(c, 12, 0, 27, 0, "#030e17", "#3f3034", "#04101a"),
      6,
    );
    halo(c, 17, 251, 57, "#010a15f9");
    for (const [x, y, r] of [
      [15, 240, 30],
      [33, 222, 24],
      [0, 220, 26],
      [17, 206, 24],
      [33, 205, 13],
      [10, 193, 16],
    ]) {
      circle(
        c,
        x,
        y,
        r,
        grad(c, x, y - r, x, y + r, "#17d38a", "#008659", "#003939", "#02212b"),
      );
    }
  });
  let tile,
    weather = -1;
  function street(d, ts) {
    const next = climate(d);
    if (next !== weather) {
      weather = next;
      const col = [
        "#435367",
        "#4c3444",
        "#071428",
        "#051f3b",
        "#304763",
        "#324058",
      ][weather];
      tile = texture(600, 740, (c) => {
        box(c, 0, 0, 600, 740, weather === 4 ? "#b9d4ea" : "#06172c");
        box(
          c,
          53,
          0,
          494,
          740,
          grad(c, 53, 0, 547, 0, "#020813", col, col, col, col, col, "#020813"),
        );
        for (const x of [50, 543]) box(c, x, 0, 7, 740, "#8393a7");
        for (let i = 0; i < 3200; i++)
          box(
            c,
            rnd() * 600,
            rnd() * 740,
            1 + rnd() * 6,
            1,
            rnd() > 0.4 ? "#b2def709" : "#02091b15",
          );
        for (let x = 103; x < 545; x += 158)
          for (const offset of [0, 66]) {
            const a = x + offset;
            box(
              c,
              a - 22,
              0,
              44,
              740,
              grad(
                c,
                a - 22,
                0,
                a + 22,
                0,
                "#00081800",
                "#00061628",
                "#00081800",
              ),
            );
          }
      });
    }
    for (let y = ((d * scaleY) % 740) - 740; y < 1000; y += 740)
      g.drawImage(tile, 0, Math.floor(y));
    for (let y = ((d * scaleY) % 146) - 146; y < 1000; y += 146)
      for (const x of [180, 300, 420])
        box(g, x - 2.7, y, 5.4, 71, "#ecf4ff", 1);
    for (const s of [1, -1]) {
      g.save();
      if (s < 0) {
        g.translate(600, 0);
        g.scale(-1, 1);
      }
      for (let y = ((d * scaleY) % 370) - 370; y < 1000; y += 370)
        g.drawImage(scenery, 0, y);
      g.restore();
    }
    if (weather === 3 && !lowPower) {
      for (let i = 0; i < 21; i++) {
        const t = (ts / 930 + i * 0.313) % 1;
        g.strokeStyle = "rgba(147,215,255," + 0.4 * (1 - t) + ")";
        g.beginPath();
        g.ellipse(
          68 + ((i * 131) % 472),
          (i * 67 + d * scaleY) % 1000,
          t * 14,
          t * 5,
          0,
          0,
          7,
        );
        g.stroke();
      }
    }
  }
  function drawCar(x, y, model, scale = 1, angle = 0, own = false) {
    g.save();
    g.translate(x, y);
    g.rotate(angle);
    g.scale(scale, scale);
    const h = [45, 54, 50, 51, 51][model];
    if (own || weather === 2) g.drawImage(beams, -72, -h - 142);
    for (const s of [-1, 1]) {
      g.drawImage(tail, s * 23 - 26, h - 4);
      if (own && weather === 3 && !state.pause && phase === "run") {
        for (let j = 0; j < (lowPower ? 6 : small ? 16 : 38); j++) {
          const t = rnd();
          box(
            g,
            s * (26 + t * (rnd() * 16 - 2)),
            h + t * 70,
            1 + rnd(),
            2,
            "rgba(199,233,255," + 0.75 * (1 - t) + ")",
          );
        }
      }
    }
    g.drawImage(sprites[model], -42, -66, 84, 132);
    g.restore();
  }
  const names = {
    nitro: "Nitro",
    shield: "Qalqon",
    wave: "Zarba",
    ghost: "Arvoh",
    slow: "Sekinlatish",
  };
  function alerts(a) {
    if (!master || !audible() || a.pause || a.done) return;
    if (a.hp === 1 && a.steps >= a.beat) {
      tone(92, 46, 0.24, 0.21);
      a.beat = a.steps + 14;
    }
    if (a.item !== a.held) {
      if (a.item) tone(620, 1190, 0.18, 0.12);
      else hiss(600, 0.18, 0.3);
      a.held = a.item;
    }
  }
  function raceEffects(a, x, y) {
    const t = a.steps;
    if (!lowPower && (a.fx.nitro || a.combo >= 2)) {
      for (let i = 0; i < 18; i++) {
        const left = i % 2 === 0,
          dy = ((i * 93 + t * 31) % 1030) - 70;
        box(
          g,
          left ? 58 + i * 1.7 : 540 - i * 1.7,
          dy,
          2,
          40 + i * 2,
          "#91faff66",
        );
      }
    }
    const rival = a.rival;
    if (rival?.trace?.length && a.points <= rival.score) {
      const tick = t / 10,
        i = Math.floor(tick),
        r = rival.trace[i],
        prev = rival.trace[i - 1] || [0, 1, 0];
      if (r) {
        const f = tick - i,
          dx = lane(prev[1] + f * (r[1] - prev[1])),
          gap = prev[0] + f * (r[0] - prev[0]) - a.d;
        const dy = y - Math.min(465, Math.max(-140, gap * scaleY));
        g.save();
        g.globalAlpha = 0.31;
        drawCar(dx, dy, rival.car, 0.92);
        g.restore();
        label(g, rival.name, dx, dy - 62, 19, "#c7baff");
      }
    }
    if (a.fx.wave) {
      g.strokeStyle = "#8afffc";
      g.lineWidth = 5;
      g.beginPath();
      g.arc(x, y, 50 + ((3 - a.fx.wave) % 1) * 300, 0, 7);
      g.stroke();
    }
  }
  function challengeHUD(a, me, x) {
    if (a.tunnel) {
      const shade = g.createRadialGradient(x, 532, 122, x, 532, 484);
      shade.addColorStop(0, "#01041400");
      shade.addColorStop(1, "#000313ed");
      box(g, 0, 0, 600, 1000, shade);
      for (let i = 0; i < 6; i++)
        for (const side of [22, 563])
          box(g, side, (i * 176 + a.d * scaleY) % 1056, 15, 42, "#ffe9a2", 6);
    }
    if (a.hp === 1) {
      const r = "#ff1833" + (a.steps % 14 < 7 ? "94" : "40");
      box(
        g,
        0,
        0,
        600,
        1000,
        grad(g, 0, 0, 600, 0, r, "#ff001100", "#ff001100", "#ff001100", r),
      );
    }
    let tip = a.tunnel
      ? "TUNNEL"
      : a.item
        ? names[a.item] + " tayyor · pastda bosing"
        : a.steps < 60
          ? "Nitroni oling"
          : a.combo
            ? "COMBO ×" + [1, 2, 3, 5, 10][a.combo]
            : "Yaqin o‘ting · combo yig‘ing";
    if (mode === "rush")
      tip = a.fx.shield ? "Qalqon faol" : "Tangalarni ketma-ket oling";
    if (a.reserve)
      label(g, "Zaxira · " + names[a.reserve], 300, 790, 19, "#9effdf");
    if (a.item === "nitro" && a.steps < 68) tip = "Nitroni bosing!";
    if (a.fx.ghost) tip = "Arvoh · " + Math.ceil(a.fx.ghost) + " s";
    if (a.fx.wave) tip = "Zarba · " + Math.ceil(a.fx.wave) + " s";
    if (a.fx.slow) tip = "Sekinlatish · " + Math.ceil(a.fx.slow) + " s";
    if (a.fx.nitro) tip = "NITRO · " + Math.ceil(a.fx.nitro) + " s";
    if (a.until > a.steps) tip = a.note;
    if (a.hp === 1 && !a.rescued)
      tip = "Jon uchun " + Math.ceil((240 - a.life) / 20) + " s chidang";
    box(g, 130, 119, 340, 38, "#001127df", 16);
    label(g, tip, 300, 146, 21, "#70ffda");
    const r = a.rival;
    const diff = (r ? r.score : record) - me.score;
    if (r || record > 0) {
      const who = r ? r.name.slice(0, 12) : "Rekord";
      label(
        g,
        diff >= 0
          ? who + "  ·  " + (diff + 1) + " ball qoldi"
          : r
            ? who + "dan o‘tdingiz!"
            : "Yangi rekord!",
        300,
        822,
        20,
        "#fff",
      );
    }
  }
  function obstacle(x, y, k) {
    if (k === "crate") {
      // After dropping the crate the van pulls ahead and leaves at the top.
      const vanY = y - 72 - Math.max(0, y - 160) ** 2 * 0.0026;
      if (vanY > -170) drawCar(x, vanY, 1, 1.27);
      box(g, x - 32, y - 28, 64, 56, "#a6511a", 4);
      box(g, x - 27, y - 24, 54, 48, "#ed9942");
      box(g, x - 6, y - 25, 12, 50, "#8a3c14");
      label(g, "!", x, y + 12, 32);
      return;
    }
    if (k === "brake" || k === "oncoming") {
      const reverse = k === "oncoming";
      const yy =
        y - Math.min(120, Math.max(0, (721 - y) * (reverse ? 0.5 : 0.25)));
      drawCar(x, yy, reverse ? 4 : 3, 1, reverse ? Math.PI : 0, reverse);
      if (!reverse && y > 280)
        for (const dx of [-21, 21]) halo(g, x + dx, yy + 42, 40, "#ff1600ff");
      label(g, reverse ? "↓" : "!", x, yy - 68, 28, "#ffb257");
      return;
    }
    if (["van", "car", "truck", "wreck"].includes(k)) {
      drawCar(
        x,
        y,
        k === "van" || k === "truck" ? 1 : x > 230 ? 4 : 3,
        k === "truck" ? 1.22 : 1,
        k === "wreck" ? 1.06 : 0,
      );
      return;
    }
    if (k === "cone") {
      for (const dx of [-28, 22]) {
        box(g, x + dx - 18, y + 11, 36, 8, "#0a1120", 3);
        g.fillStyle = grad(
          g,
          x + dx - 16,
          0,
          x + dx + 16,
          0,
          "#973100",
          "#ffab30",
          "#ff4d00",
          "#9e2b00",
        );
        g.drawImage(tail, x + dx - 26, y + 16, 52, 41);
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
      if (k === "oil") {
        g.save();
        g.translate(x, y);
        const pool = new Path2D(
          "M-41 -29C-40 -53 55 -41 40 -20S49 -8 35 10S7 38 -22 43S-17 25 -42 15S-14 -9 -41 -29",
        );
        g.fillStyle = grad(
          g,
          -34,
          -22,
          25,
          28,
          "#070e21",
          "#173957",
          "#29564f",
          "#50306a",
          "#171730",
          "#03091a",
        );
        g.fill(pool);
        g.strokeStyle = "#020717";
        g.lineWidth = 3;
        g.stroke(pool);
        g.restore();
        return;
      }
      g.ellipse(x, y, 48, 29, -0.4, 0, 7);
      g.fillStyle = "#050e1c";
      g.fill();
      g.strokeStyle = k === "oil" ? "#ac7cff" : "#8391a3";
      g.lineWidth = 4;
      g.stroke();
      label(g, k === "oil" ? "≈" : "!", x, y + 10, 31);
    } else if (k === "coin") {
      halo(g, x, y, 53, "#ffae2599");
      circle(g, x, y, 25, "#b96a14");
      circle(g, x, y - 3, 24, "#fff59a");
      circle(
        g,
        x,
        y - 3,
        20,
        grad(g, x, y - 23, x, y + 17, "#ffdf44", "#ff9c14"),
      );
      label(g, "★", x, y + 6, 26, "#a65308");
    } else {
      const color =
        {
          shield: "#48caff",
          repair: "#ff4864",
          double: "#f9af2d",
          nitro: "#ff7729",
        }[k] || "#865ae9";
      halo(g, x, y, 69, color + "da");
      halo(g, x, y + 43, 26, color + "72");
      circle(g, x, y, 30, "#fffaff");
      circle(
        g,
        x,
        y,
        27,
        grad(g, x, y - 27, x, y + 27, color, "#250c44", color),
      );
      label(g, icons[k], x, y + 10, 29);
      if (solo && names[k]) label(g, names[k], x, y + 55, 19, "#fff");
    }
  }
  const heart = new Path2D("M0 14 C-25 -3 -7 -17 0 -7 C7 -17 25 -3 0 14");
  let slowFrames = 0,
    lowPower =
      navigator.deviceMemory <= 2 || navigator.hardwareConcurrency <= 2;
  let drawnX = 1;
  let distance = 0,
    viewId,
    pausedFrame = false;
  let tilt = 0,
    lastX = 1,
    lastTime = 0;
  function render() {
    if (!state || !shell.open) return;
    frame = requestAnimationFrame(render);
    const s = state,
      p = s.players.find((q) => q.id === s.view),
      me = s.players.find((q) => q.id === s.me),
      ts = performance.now();
    if (document.hidden || (s.pause && pausedFrame)) return;
    const elapsed = ts - lastTime;
    if (elapsed < (lowPower ? 30 : 15)) return;
    if (!lowPower && !s.pause && elapsed < 200) {
      slowFrames = Math.max(0, slowFrames + (elapsed > 38 ? 2 : -1));
      if (slowFrames >= 22) lowPower = true;
    }
    pausedFrame = s.pause;
    lastTime = ts;
    if (p.id !== viewId) {
      drawnX = lastX = p.x;
      tilt = 0;
    }
    const step = Math.min(elapsed, 60) * 0.006;
    drawnX += Math.max(-step, Math.min(step, p.x - drawnX));
    if (!s.pause) {
      tilt =
        phase === "count"
          ? 0
          : Math.max(
              -0.31,
              Math.min(0.31, tilt * 0.79 + (drawnX - lastX) * 0.49),
            );
      lastX = drawnX;
    }
    // Bridge short gaps between server packets, never predict hits or scores.
    const playing = phase === "run" && !s.pause;
    const velocity = p.speed / 3.6;
    const target = p.d + Math.min(0.5, (ts - nowAt) / 1000) * velocity;
    if (
      !playing ||
      p.id !== viewId ||
      elapsed > 250 ||
      Math.abs(target - distance) > 14
    ) {
      distance = p.d;
    } else {
      const projected = distance + (velocity * elapsed) / 1000;
      distance = Math.max(
        distance,
        Math.min(p.d + 0.5 * velocity, projected + (target - projected) * 0.32),
      );
    }
    viewId = p.id;
    const d = distance,
      rain = climate(d) === 3,
      snow = climate(d) === 4;
    street(d, ts);
    const center = single() ? 721 : 651;
    for (const [at, items] of visualRows) {
      const gap = at - d,
        y = center - gap * scaleY;
      if (y < -175 || y > 1170) continue;
      for (const [target, k, from] of items) {
        const shift = Math.min(1, Math.max(0, (gap - 25) / 34));
        let ox = lane(target + (from - target) * shift);
        if (
          solo?.fx.wave &&
          !names[k] &&
          k !== "repair" &&
          gap < 42 &&
          gap >= -4
        ) {
          // Displace only obstacles the active wave can actually clear.
          if (gap <= (solo.fx.wave * p.speed) / 3.6) {
            const dir = target === 0 ? -1 : 1;
            ox += dir * (42 - gap) * 14;
          }
        }
        // All projections cross the player at exactly the server impact distance.
        const rate = { car: 12.8, van: 11.4, truck: 10.6, oncoming: 13.6 }[k];
        if (rate) {
          const cy = center - gap * rate;
          if (cy < -245 || cy > 1150) continue;
          const model =
            k === "truck" || k === "van"
              ? 1
              : k === "oncoming"
                ? 4
                : at % 2
                  ? 3
                  : 2;
          drawCar(ox, cy, model, k === "truck" ? 1.13 : 0.94, Math.PI, true);
        } else obstacle(ox, y, k);
        if (k === "train" && gap > 42)
          label(g, "⚠", lane(target), 158, 33, "#ffb957");
      }
    }
    for (const [x, at] of s.oil)
      obstacle(lane(x), center - (at - d) * scaleY, "oil");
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
    const x = lane(drawnX);
    if (solo?.challenge) raceEffects(solo, x, center);
    if (p.fx.includes("shield") || p.fx.includes("safe")) {
      circle(g, x, center, 67, "#3fdcff33");
      g.strokeStyle = "#76ffed";
      g.lineWidth = 4;
      g.stroke();
    }
    if (p.fx.includes("nitro"))
      for (const dx of [-17, 17]) box(g, x + dx, center + 42, 6, 64, "#3cefff");
    if (solo?.fx.ghost) g.globalAlpha = 0.42;
    drawCar(
      x,
      center,
      p.c,
      1.04,
      p.fx.includes("slip") ? 0.23 * Math.sin(ts / 60) : tilt,
      true,
    );
    g.globalAlpha = 1;
    if (!single()) label(g, me.hp ? "Siz" : p.n, x, center - 70, 24, "#76ffca");
    if (rain) {
      for (let j = 0; j < 3; j++) {
        g.strokeStyle = ["#90c3e542", "#a1cdee29", "#8abded52"][j];
        g.lineWidth = 1 + j * 0.23;
        g.beginPath();
        for (let a = 0; a < (lowPower ? 12 : small ? 24 : 48); a++) {
          const y = ((a * 199 + j * 71 + ts * (0.68 + 0.14 * j)) % 1080) - 50,
            x = (a * 223 + j * 43 - y * 0.36 + 720) % 680;
          g.moveTo(x, y);
          g.lineTo(x - 5 - j * 5, y + 14 + j * 14);
        }
        g.stroke();
      }
    }
    if (snow)
      for (let i = 0; i < 100; i++)
        circle(
          g,
          (i * 137 + 8 * Math.cos(ts / 830 + i)) % 600,
          (i * 53 + ts * 0.12) % 1000,
          2,
          "#fff9",
        );
    if (solo?.challenge) challengeHUD(solo, me, x);
    if (weather === 5 || p.fx.includes("fog"))
      box(g, 0, 0, 600, 590, grad(g, 0, 0, 0, 590, "#b9cbdcee", "#b9cbdd00"));
    box(
      g,
      0,
      0,
      600,
      162,
      grad(g, 0, 0, 0, 162, "#010b1dec", "#011126ce", "#01142500"),
    );
    if (mode === "rush" && solo) {
      const left = Math.max(0, 60 - (solo.steps + solo.penalty) / 20);
      label(
        g,
        left.toFixed(1) + " s",
        18,
        52,
        32,
        left <= 10 ? "#ff5968" : "#ffe27a",
        "left",
      );
      box(
        g,
        14,
        6,
        (572 * left) / 60,
        5,
        left <= 10 ? "#ff5968" : "#ffd451",
        2,
      );
    } else
      for (let j = 0; j < 3; j++) {
        g.save();
        g.translate(30 + j * 33, 38);
        g.fillStyle =
          j < me.hp
            ? grad(g, 0, -9, 0, 15, "#ff7775", "#ff343a", "#da0b26")
            : "#45506a";
        g.fill(heart);
        g.restore();
      }
    const fmt = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
    const title = single()
      ? fmt(me.score)
      : mode === "survival"
        ? s.players.filter((q) => q.hp).length +
          "/" +
          s.players.length +
          " qoldi"
        : s.players.indexOf(me) + 1 + "/" + s.players.length + " o‘rin";
    g.textAlign = "center";
    g.font = "900 62px Arial";
    g.fillStyle = "#fff";
    g.shadowColor = "#010812";
    g.shadowBlur = small ? 0 : 7;
    g.fillText(title, 300, 66, 302);
    g.shadowBlur = 0;
    if (single()) {
      label(g, "Rekord", 294, 105, 27, "white", "right");
      label(
        g,
        fmt(Math.max(record, me.score)),
        307,
        105,
        28,
        "#45f5be",
        "left",
      );
    } else
      label(
        g,
        me.hp ? Math.floor(me.d) + " m" : "Tomosha · " + p.n,
        300,
        104,
        23,
        "#61ffcb",
      );
    label(g, me.speed + " km/h", 18, 88, 19, "#ccdeef", "left");
    label(
      g,
      me.fx.map((k) => icons[k]).join(" "),
      18,
      137,
      27,
      "#ffcb56",
      "left",
    );
    if (
      phase === "run" &&
      !s.pause &&
      ((!solo && ts - nowAt > 600) || (solo && !course.length))
    ) {
      label(g, "Internet sekin…", 300, 168, 25, "#ffca6b");
    }
    if (phase === "count" || s.pause) {
      box(g, 0, 0, 600, 1000, "#0610268f");
      label(
        g,
        solo?.done ? "Natija…" : s.pause ? "Pauza" : String(s.count),
        300,
        515,
        78,
      );
    }
  }
  window.openDrive = () => home();
})();
