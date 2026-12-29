import { marked } from "../vendor/marked.js";
const escape = (s) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
export function markdown(source, node, nodes) {
  const renderer = new marked.Renderer();
  renderer.html = ({ text }) => escape(text);
  renderer.image = ({ text }) => escape(text);
  renderer.link = function ({ href, tokens }) {
    const label = this.parser.parseInline(tokens);
    try {
      const url = new URL(href, new URL(node.markdownPath, "https://docs.invalid/"));
      if (url.origin === "https://docs.invalid") {
        const target = nodes.find((n) => n.markdownPath === decodeURIComponent(url.pathname.slice(1)));
        if (target) return '<button data-node="' + escape(target.id) + '">' + label + "</button>";
      }
      const external = new URL(href, node.githubUrl);
      if (["http:", "https:"].includes(external.protocol))
        return '<a target="_blank" rel="noopener" href="' + escape(external.href) + '">' + label + "</a>";
    } catch {
      return label;
    }
    return label;
  };
  renderer.code = ({ text }) => '<pre><button class="copy">복사</button><code>' + escape(text) + "</code></pre>";
  class SafeTokenizer extends marked.Tokenizer {
    html() {
      return undefined;
    }
  }
  return marked.parse(source.replace(/^---\r?\n[\s\S]*?\r?\n---(?:\r?\n|$)/, ""), {
    renderer,
    tokenizer: new SafeTokenizer(),
  });
}
