import { marked } from "../vendor/marked.js";
const escape = (s) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
export function markdown(source, node, nodes) {
  const renderer = new marked.Renderer();
  let firstHeading = true;
  renderer.heading = function (token) {
    const duplicate = firstHeading && token.depth === 1 && token.text.trim() === node.title;
    firstHeading = false;
    return duplicate ? "" : marked.Renderer.prototype.heading.call(this, token);
  };
  renderer.html = ({ text }) => escape(text);
  renderer.image = ({ text }) => escape(text);
  renderer.link = function ({ href, tokens }) {
    const label = this.parser.parseInline(tokens);
    try {
      const url = new URL(href, new URL(node.markdownPath, "https://docs.invalid/"));
      if (url.origin === "https://docs.invalid") {
        const target = nodes.find((n) => n.markdownPath === decodeURIComponent(url.pathname.slice(1)));
        if (target)
          return '<a href="' + escape(target.githubUrl) + '" data-node="' + escape(target.id) + '">' + label + "</a>";
      }
      const external = new URL(href, node.githubUrl);
      if (["http:", "https:"].includes(external.protocol))
        return '<a target="_blank" rel="noopener" href="' + escape(external.href) + '">' + label + "</a>";
    } catch {
      return label;
    }
    return label;
  };
  renderer.tablecell = function (token) {
    const cell = marked.Renderer.prototype.tablecell.call(this, token);
    return cell.replace(/<code>([^<]*)<\/code>/g, (_, text) =>
      "<code>" + text.replace(/[-_/.](?=.)/g, "$&<wbr>") + "</code>",
    );
  };
  renderer.code = ({ text }) =>
    '<div class="code-block"><div class="code-head"><button type="button" class="copy">복사</button></div><pre><code>' +
    escape(text) +
    "</code></pre></div>";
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
