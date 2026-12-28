"use strict";

const $ = selector => document.querySelector(selector);
const canvas = $("canvas");
const ink = "#12383c", black = "#11282d", cream = "#f8eed4", white = "#fffcf0";
const sun = canvas.dataset.sun;
let ctx;

// A thousand drawing units span the trim width. Anchor type to the edges,
// keep circles round, and let the water take up the change in proportions.
function shape(colour, outline) {
  ctx.fillStyle = colour;
  ctx.fill(new Path2D(outline));
}

function disc(colour, x, y, radius) {
  ctx.fillStyle = colour;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, 2 * Math.PI);
  ctx.fill();
}

function crane(x, y, size) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(size, size);
  // Far wing, trailing legs and toes.
  shape(black, "M485 558 Q368 604 247 835 Q301 831 374 762 L350 813 Q417 783 491 651Z");
  shape("#e0d7bb", "M546 562 Q491 692 382 773 L403 728 L326 779 Q362 646 484 554Z");
  shape(black, "M449 584 L105 694 L67 696 L98 688 L71 686 L106 684 L436 570Z");
  shape(black, "M418 588 L130 721 L92 726 L123 716 L96 714 L134 711 L445 556Z");
  // Long neck, black throat, crown and ochre bill.
  shape(black, "M511 541 Q600 550 747 473 C762 464 799 474 803 494 C775 491 767 510 742 504 Q615 585 527 598Z");
  shape(white, "M523 543 Q611 543 741 474 Q768 461 786 482 Q761 477 738 494 Q606 570 535 570Z");
  shape("#c02d21", "M747 471 Q779 452 798 485 L777 477Z");
  shape("#c7964c", "M796 482 L932 470 L801 497Z");
  shape(black, "M800 492 L932 470 L801 497Z");
  disc(cream, 785, 487, 4);
  disc(black, 786, 487, 2);
  // Tail and white mantle. The forward edge of the wing cuts across the sun.
  shape(black, "M470 545 Q361 542 247 655 L321 631 L276 666 L431 598Z");
  shape(white, "M305 625 Q351 556 449 524 Q496 505 597 537 Q579 580 508 601 Q448 630 305 625Z");
  shape("#e1d7b8", "M313 621 Q416 587 524 593 Q446 630 313 625Z");
  shape(black, "M537 553 Q518 417 391 316 Q288 288 99 298 L206 330 L79 335 L193 365 L104 384 L233 406 L145 431 L249 449 L187 478 L309 481 L260 510 L372 508 L320 534 L455 553Z");
  shape(white, "M574 548 Q552 429 420 330 Q352 286 201 301 L302 354 L221 342 L331 401 L259 382 L360 442 L286 425 L392 486 L333 478 Q423 551 514 574Z");
  shape("#e0d7bb", "M515 494 Q452 365 287 313 Q410 365 515 494 M481 501 Q419 422 328 398Z");
  ctx.restore();
}

function wetland(height) {
  let seed = 49;
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  ctx.fillStyle = cream;
  ctx.fillRect(0, 0, 1000, height);
  const horizon = height - 455;
  const rise = (horizon - 795) * .36;
  disc(sun, 627, 532 + rise, 268);
  // Narrow gaps in the ink imply moving air.
  for (let i = 0; i < 32; i++) {
    const x = random() * 870, y = 620 + rise + random() * 198;
    shape(cream, `M${x} ${y} l${70 + random() * 278} -6 l-240 9Z`);
  }
  ctx.save();
  ctx.translate(0, horizon);
  shape("#899d88", "M0 -90 Q210 -75 355 -19 Q422 -7 623 -37 Q784 -79 1000 -83 V120 H0Z");
  shape("#426865", "M0 -12 Q357 64 620 -5 Q770 -43 1000 -33 V124 H0Z");
  ctx.fillStyle = "#acb9a0";
  ctx.fillRect(0, 16, 1000, 166);
  for (let i = 0; i < 360; i++) {
    const x = random() * 1050 - 40, y = 18 + random() * 135;
    const reflection = Math.abs(x - 590) < 123 + 40 * random();
    shape(reflection ? (i % 2 ? sun : cream) : "#426865",
          `M${x} ${y} h${random() * 140} l-90 ${random() * 6}Z`);
  }
  shape(ink, "M0 26 Q207 30 391 108 Q606 162 1000 67 V455 H0Z");
  for (let i = 0; i < 105; i++) {
    const side = i % 2 ? 1 : -1;
    const foot = random() ** 1.8 * (side > 0 ? .6 : 1);
    const stem = 40 + (1 - foot) * random() * (side > 0 ? Math.min(218, horizon - 645) : 298);
    ctx.save();
    ctx.translate((side > 0 ? 0 : 1000) + side * foot * 340, 115 + random() * 50);
    ctx.rotate(side * (.04 + random() * (side > 0 ? .25 : .42)));
    shape(ink, `M-4 0 Q-12 ${-stem / 2} 0 ${-stem} Q-5 ${-stem / 2} 5 0Z`);
    if (i % 3) shape(ink, `M0 ${-stem + 18} q-18 -33 5 -66 q7 45 -5 66Z`);
    ctx.restore();
  }
  ctx.restore();
  crane(0, rise, 1);
  if (canvas.dataset.cranes === "2") crane(510, 564 + rise, .29);

  // Grain belongs to the ink and paper. Add the lettering afterwards.
  const layer = ctx.getImageData(0, 0, canvas.width, canvas.height);
  for (let i = 0; i < layer.data.length; i += 4) {
    const grain = (random() - .5) * 18;
    for (let channel = 0; channel < 3; channel++) layer.data[i + channel] += grain;
  }
  ctx.putImageData(layer, 0, 0);
}

function lettering(height) {
  const sans = 'Arial, "Microsoft YaHei", sans-serif';
  const serif = '"Source Han Serif SC", SimSun, serif';
  function line(text, x, top, width, size, font = sans, colour = ink, right = false) {
    if (!text) return;
    ctx.font = `600 ${size}px ${font}`;
    ctx.textAlign = right ? "right" : "left";
    const bounds = ctx.measureText(text);
    const y = top + bounds.actualBoundingBoxAscent;
    const left = x - bounds.actualBoundingBoxLeft;
    const end = x + bounds.actualBoundingBoxRight;
    if (left < 50 || end > 950 || end - left > width ||
        y + bounds.actualBoundingBoxDescent > Math.min(top + size * 1.15, height - 50)) {
      throw new Error(`文字越界，请重新排版并刷新。检查「${text}」`);
    }
    ctx.fillStyle = colour;
    ctx.fillText(text, x, y);
  }
  const title = $("h1").textContent.trim();
  if (!title) throw new Error("请填写展名后刷新。");
  line(title, 60, 62, 620, title.length > 3 ? 143 : 166, serif);
  line($("#kind").textContent.trim(), 936, 70, 232, 34, sans, ink, true);
  line($("#english").textContent.trim(), 68, 242, 860, 36, "Georgia, serif");
  line($("#date").textContent.trim(), 64, height - 253, 423, 51, sans, cream);
  line($("#hours").textContent.trim(), 68, height - 178, 423, 32, sans, cream);
  line($("#venue").textContent.trim(), 936, height - 248, 422, 41, sans, cream, true);
  const lines = $("#description").innerText.trim().split("\n");
  if (lines.length > 2) throw new Error("导语最多排两行，请调整文字或版面后刷新。");
  lines.forEach((text, i) => line(text, 68, height - 90 - 42 * (lines.length - i - 1),
                                 862, 30, sans, cream));
}

async function preview() {
  const {width, height} = canvas;
  if (width < 480 || width > 2400 || height / width < 1.25 || height / width > 1.4 ||
      !/^#[0-9a-f]{6}$/i.test(sun) || !["1", "2"].includes(canvas.dataset.cranes)) {
    throw new Error("检查画宽（480–2400 px）、高宽比（1.25–1.4）、日色和鹤数，修改后刷新。");
  }
  ctx = canvas.getContext("2d", {willReadFrequently: true});
  if (!ctx || !window.Path2D) throw new Error("无法绘制，请换用支持 Canvas 2D 与 Path2D 的浏览器。");
  await document.fonts.ready;
  ctx.scale(width / 1000, width / 1000);
  const artHeight = 1000 * height / width;
  wetland(artHeight);
  lettering(artHeight);
  $("figure").hidden = false;
  $("#size").textContent = `${width} × ${height} px`;
  $("input").onchange = event => $("figure").classList.toggle("guides", event.target.checked);
  $("#tools").hidden = false;
  if (!canvas.toBlob) {
    $("button").hidden = true;
    throw new Error("仅能预览。浏览器缺少 PNG 编码，请更换浏览器。");
  }
  $("button").onclick = () => {
    if ($("button").getAttribute("aria-disabled") === "true") return;
    $("button").setAttribute("aria-disabled", "true");
    $("#status").textContent = "正在生成 PNG…";
    canvas.toBlob(blob => {
      $("button").removeAttribute("aria-disabled");
      if (!blob) {
        $("#status").textContent = "PNG 编码失败，请降低尺寸或更换浏览器。";
        return;
      }
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = `poster-${width}x${height}.png`;
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
      $("#status").textContent = "请在下载目录重开 PNG，核对尺寸和内容。";
    }, "image/png");
  };
  $("#status").textContent = "安全线不随图导出。请核对字形与行尾。";
}

preview().catch(error => { $("#status").textContent = error.message; });
