// Worker "artigos" no Cloudflare: serve artigos.mnrs.com.br.
//
// Não guarda conteúdo. Busca os arquivos da pasta site/ do branch main deste
// repositório no GitHub e entrega ao navegador. Publicar = dar push em main.
// Guarda a última cópia boa por 30 dias para continuar no ar se o GitHub falhar.
//
// Este arquivo é a fonte do Worker. Mudou aqui, é preciso reenviar ao Cloudflare
// (ver "Produção" no CLAUDE.md).

const ORIGEM = "https://raw.githubusercontent.com/caiooliveirac/artigos/main/site/";

const ARQUIVOS = {
  "/": ["index.html", "text/html; charset=utf-8"],
  "/index.html": ["index.html", "text/html; charset=utf-8"],
  "/sw.js": ["sw.js", "text/javascript; charset=utf-8"],
  "/app.webmanifest": ["app.webmanifest", "application/manifest+json; charset=utf-8"],
  "/icone-180.png": ["icone-180.png", "image/png"],
  "/icone-192.png": ["icone-192.png", "image/png"],
  "/icone-512.png": ["icone-512.png", "image/png"],
};

const SEGURANCA = {
  "X-Robots-Tag": "noindex",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
  "Content-Security-Policy":
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com; " +
    "style-src 'unsafe-inline'; img-src 'self' data:; font-src data:; connect-src 'self' https://cloudflareinsights.com; " +
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
};

const FRESCO_S = 120; // tempo em que a borda reaproveita a cópia sem consultar o GitHub
const RESERVA_S = 30 * 24 * 3600;

function texto(mensagem, status, extra) {
  return new Response(mensagem, {
    status,
    headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store", ...SEGURANCA, ...extra },
  });
}

export default {
  async fetch(request, env, ctx) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return texto("Método não permitido.", 405, { Allow: "GET, HEAD" });
    }
    const url = new URL(request.url);
    const arquivo = ARQUIVOS[url.pathname];
    if (!arquivo) return texto("Página não encontrada.", 404);
    const [nome, tipo] = arquivo;

    const cache = caches.default;
    const chaveFresca = new Request(url.origin + "/__copia/fresca/" + nome);
    const chaveReserva = new Request(url.origin + "/__copia/reserva/" + nome);

    let corpo;
    const fresca = await cache.match(chaveFresca);
    if (fresca) {
      corpo = await fresca.arrayBuffer();
    } else {
      let resposta = null;
      try {
        resposta = await fetch(ORIGEM + nome, { headers: { "User-Agent": "artigos-worker" } });
      } catch (erro) {
        console.log(JSON.stringify({ evento: "origem_inacessivel", arquivo: nome, erro: String(erro) }));
      }
      if (resposta && resposta.ok) {
        corpo = await resposta.arrayBuffer();
        const copia = (segundos) =>
          new Response(corpo, { headers: { "Content-Type": tipo, "Cache-Control": "public, max-age=" + segundos } });
        ctx.waitUntil(Promise.all([cache.put(chaveFresca, copia(FRESCO_S)), cache.put(chaveReserva, copia(RESERVA_S))]));
      } else {
        if (resposta) console.log(JSON.stringify({ evento: "origem_com_erro", arquivo: nome, status: resposta.status }));
        const reserva = await cache.match(chaveReserva);
        if (!reserva) return texto("O site está temporariamente fora do ar. Tente de novo em um minuto.", 503);
        corpo = await reserva.arrayBuffer();
      }
    }

    return new Response(request.method === "HEAD" ? null : corpo, {
      status: 200,
      headers: { "Content-Type": tipo, "Cache-Control": "no-cache", ...SEGURANCA },
    });
  },
};
