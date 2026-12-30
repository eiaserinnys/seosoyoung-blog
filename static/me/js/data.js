export const remote = "https://raw.githubusercontent.com/eiaserinnys/seosoyoung/main/data/graph.json";
export function normalize(g) {
  const byId = new Map(g.nodes.map((n) => [n.id, n]));
  if (
    g.schemaVersion !== "1.1" ||
    !byId.size ||
    byId.size !== g.nodes.length ||
    g.nodes.some(
      (n) =>
        !n.id ||
        !n.title ||
        !n.markdownPath ||
        !Array.isArray(n.profiles) ||
        ![n.rawUrl, n.githubUrl].every((url) => new URL(url).protocol === "https:"),
    ) ||
    g.edges.some((e) => !byId.has(e.source) || !byId.has(e.target)) ||
    !["digest-post", "seosoyoung-shorts"].every(
      (id) =>
        g.presentationScenarios
          .find((s) => s.id === id)
          ?.steps.map((s) => s.id)
          .join() === "boot,search,dynamic_load,chain_expand",
    )
  )
    throw Error("그래프 형식 오류");
  return { ...g, byId };
}
async function read(url, get) {
  const response = await get(url, { signal: AbortSignal.timeout(8000) });
  if (!response.ok) throw Error(response.status);
  return response;
}
export async function loadGraph(get = fetch) {
  const graph = async (url) => normalize(await (await read(url, get)).json());
  try {
    return await graph(remote);
  } catch {
    return graph("./data/graph.json");
  }
}
export async function body(node, get = fetch) {
  return (await read(node.rawUrl, get)).text();
}
export const modes = { always: "필수", scoped: "프로필별", on_demand: "요청 시", catalog: "카탈로그" };
export const marks = { identity: "✦", rule: "◆", skill: "⬢", catalog: "●" };
export const kindOf = n => isIdentityNode(n) ? "identity" : n.category;
export function isIdentityNode(n) {
  return n.category === "rule" && (n.subcategory === "seosoyoung" ||
    (n.subcategory === "writer" && ["general", "rules"].includes(n.slug)));
}
export function filter(nodes, { category, profile, mode, q = "" }) {
  const key = q.trim().toLowerCase();
  const rank = ({ title }) => {
    const name = title.toLowerCase();
    return name === key || name === key + ".md" ? 0 : name.startsWith(key) ? 1 : name.includes(key) ? 2 : 3;
  };
  const found = nodes.filter(
    (n) =>
      (category === "identity" ? isIdentityNode(n) : !category || category === n.category) &&
      (!mode || mode === n.loadMode) &&
      (!profile || n.profiles.includes(profile)) &&
      [n.title, n.slug, n.summary, ...(n.tags || [])].join(" ").toLowerCase().includes(key),
  );
  return key ? found.sort((a, b) => rank(a) - rank(b)) : found;
}

export function fallbackCount(nodes, options) {
  return options.profile ? filter(nodes, { ...options, profile: "" }).length : 0;
}
