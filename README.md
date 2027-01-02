# 桜非存の博客

桜非存的个人博客，以中文文章阅读为中心。

[线上访问](https://sakurc.github.io/blog/) · [源代码](https://github.com/Sakurc/blog)

## 设计意图

页面以中性黑灰为主，樱粉用于少量点缀。导航只保留关于、搜索和深浅色切换，提供明暗两种模式。

中文排版参考 cuvii.dev《字体排版》的原则：正文栏宽约 42rem，约容纳 38–40 字一行；字号 17px，行高 1.85。标题内部紧凑、与上下文留足间距，并通过 `text-wrap: balance/pretty` 改善换行，通过 `text-autospace` 自动调整中英文之间的间隙。

## 与 AstroPaper 的关系

本站基于 [AstroPaper](https://github.com/satnaing/astro-paper) 二次修改，调整了视觉样式、导航、中文排版、字体加载、搜索、分享图及页脚。页脚保留「基于 AstroPaper 的博客」说明，原主题版权归 Sat Naing。

## 技术与结构

使用 Astro 7、TypeScript 和 Tailwind CSS v4。构建时生成静态页面，部署到 GitHub Pages 的 `gh-pages` 分支。

- **字体**：全站使用霞鹜文楷 GB（LXGW WenKai GB），代码区使用等宽字体。字体切片自托管于 `public/fonts/lxgw-wenkai-gb/`，浏览器按页面用字下载所需分片，无需连接 Google Fonts。
- **搜索**：支持站内中文子串搜索，即按输入的连续文字查找文章；空查询列出全部文章。
- **分享图**：使用固定的 OG 图，即链接分享时显示的预览图片。文件为 `public/og-collage-v2.jpg`，尺寸 1200 × 630，已关闭动态生成。

文章位于 `src/content/posts/`，关于页为 `src/content/pages/about.md`，站点配置集中在 `astro-paper.config.ts`。

## 本地运行

需要 Node.js ≥ 22.23.4。

```sh
npm install
npm run dev
```

构建使用 `npm run build`，依次执行 `astro check` 和 `astro build`。构建后可用 `npm run preview` 本地预览；代码检查使用 `npm run lint`。

## 版权

仓库代码沿用 [MIT 许可](LICENSE)，保留 AstroPaper 原作者的版权声明：Copyright Sat Naing。

霞鹜文楷 GB 使用 OFL 许可。本站文章内容版权归桜非存所有，不包含在代码的 MIT 许可范围内。
