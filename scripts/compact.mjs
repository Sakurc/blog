// 仅处理已标记的经典脚本和题图，用源位置替换，避免重新序列化页面正文。
import { readdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { parse } from "parse5";
import { minifySync } from "vite";
import sharp from "sharp";

const image = "images/you-dont-have-to-be-my-answer/zuowen-timu.jpg";
function compactPage(html, dimensions) {
  const edits = [];
  function visit(node) {
    const attr = name => node.attrs?.find(a => a.name === name)?.value;
    const loc = node.sourceCodeLocation;
    if (
      node.tagName === "script" &&
      loc?.endTag &&
      attr("data-compact") !== undefined &&
      !attr("src") &&
      !attr("type")
    ) {
      const start = loc.startTag.endOffset;
      const end = loc.endTag.startOffset;
      const raw = html.slice(start, end);
      const result = minifySync("inline.js", raw, {
        module: false,
        mangle: { toplevel: false },
      });
      if (
        !result.errors.length &&
        result.code &&
        result.code.length < raw.length &&
        !/<\/script|<!--/i.test(result.code)
      ) {
        edits.push([start, end, result.code.trim()]);
      }
    }
    if (
      node.tagName === "img" &&
      loc?.startTag &&
      attr("src") === "/blog/" + image &&
      dimensions &&
      !attr("width") &&
      !attr("height")
    ) {
      const { width, height } = dimensions;
      if (width && height) {
        const start = loc.startTag.startOffset + 4;
        edits.push([
          start,
          start,
          ' width="' + width + '" height="' + height + '"',
        ]);
      }
    }
    for (const c of node.childNodes ?? []) visit(c);
  }
  visit(parse(html, { sourceCodeLocationInfo: true }));
  for (const [a, b, text] of edits.reverse())
    html = html.slice(0, a) + text + html.slice(b);
  return html;
}

export async function compact(dir) {
  const root = fileURLToPath(dir);
  const files = await readdir(root, { recursive: true });
  const dimensions = files.includes(path.normalize(image))
    ? await sharp(path.join(root, image)).metadata()
    : null;
  for (const file of files.filter(f => f.endsWith(".html"))) {
    const name = path.join(root, file);
    const html = await readFile(name, "utf8");
    const result = compactPage(html, dimensions);
    if (result !== html) await writeFile(name, result);
  }
}
