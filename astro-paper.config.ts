import { defineAstroPaperConfig } from "./src/types/config";

export default defineAstroPaperConfig({
  site: {
    url: "https://sakurc.github.io/blog/",
    title: "桜非存の博客",
    description: "桜非存的随记。想到什么写什么，更新看缘分。",
    author: "桜非存",
    profile: "https://sakurc.github.io/blog/about/",
    ogImage: "og-collage-v2.jpg",
    lang: "zh-CN",
    timezone: "Asia/Taipei",
    dir: "ltr",
  },
  posts: {
    perPage: 4,
    perIndex: 4,
  },
  features: {
    lightAndDarkMode: true,
    dynamicOgImage: false,
    showArchives: true,
    showBackButton: true,
    editPost: { enabled: false },
    search: "pagefind",
    toc: true,
  },
  socials: [
    { name: "github",   url: "https://github.com/Sakurc" },
    { name: "x",        url: "https://x.com/shiseioko" },
    { name: "mail",     url: "mailto:shiseioko@gmail.com" },
  ],
  shareLinks: [],
});