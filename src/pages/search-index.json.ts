import type { APIRoute } from "astro";
import { getCollection } from "astro:content";
import { getSortedPosts } from "@/utils/getSortedPosts";
import { getPostUrl } from "@/utils/getPostPaths";
import config from "@/config";

const dateFormatter = new Intl.DateTimeFormat("en-US", {
  timeZone: config.site.timezone,
  month: "2-digit",
  day: "2-digit",
});

// Plain substring index: Pagefind tokenises Chinese into single characters,
// so a query like 人工智能 matched any post containing 人 or 工. Searching
// the raw text for the exact substring avoids those false positives.
export const GET: APIRoute = async () => {
  const posts = getSortedPosts(await getCollection("posts"));
  const index = posts.map(post => ({
    title: post.data.title,
    description: post.data.description,
    date: dateFormatter.format(post.data.pubDatetime).replace("/", "."),
    url: getPostUrl(post.id, post.filePath),
    text: (post.body ?? "")
      .replace(/<!--[\s\S]*?-->/g, " ")
      .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
      .replace(/<[^>]+>/g, " ")
      .replace(/[#*_`~>]/g, " ")
      .replace(/\s+/g, " ")
      .trim(),
  }));
  return new Response(JSON.stringify(index), {
    headers: { "Content-Type": "application/json" },
  });
};
