// cut a tall screenshot into tiles: node tiles.cjs in.png prefix tileHeight
const sharp = require(process.env.SHARP || "sharp");
(async () => {
  const [inp, prefix, th] = [process.argv[2], process.argv[3], parseInt(process.argv[4] || "1500", 10)];
  const meta = await sharp(inp).metadata();
  let i = 0;
  for (let top = 0; top < meta.height; top += th) {
    const h = Math.min(th, meta.height - top);
    await sharp(inp).extract({ left: 0, top, width: meta.width, height: h }).toFile(`${prefix}-${String(i).padStart(2, "0")}.png`);
    i++;
  }
  console.log(meta.width, meta.height, i, "tiles");
})();
