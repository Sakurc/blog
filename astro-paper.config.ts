import { defineAstroPaperConfig } from "./src/types/config";

export default defineAstroPaperConfig({
  site: {
    url: "https://sakurc.github.io/blog/",
    title: "桜非存",
    description: "进入混沌时代，偶尔写点东西。",
    author: "桜非存",
    profile: "https://sakurc.github.io/",
    ogImage: "default-og.jpg",
    lang: "zh-CN",
    timezone: "Asia/Bangkok",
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