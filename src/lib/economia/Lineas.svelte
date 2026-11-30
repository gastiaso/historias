<!--
	Las series mes a mes. Economía de España en teja y línea continua; economía personal en azul y discontinua.
	Estados: linea-total (las dos medidas, todos los entrevistados; la primera vez se dibuja con el scroll),
	bloques-espana y bloques-personal (una medida en tres líneas: izquierda, centro y derecha, de más a menos intensa
	y con su nombre al final de cada línea). El mes sin preguntas de economía queda como hueco.
-->
<script>
	import { decimal, entero, mes, porcentaje } from '$lib/formato.js';
	import { numeroMes, partir } from '$lib/graficos/comun.js';

	let { w, h, zona, estado, revelado, serie, rotulos, visible, fs } = $props();

	const uid = $props.id();
	const BLOQUES = ['izq', 'centro', 'der'];
	const NOMBRE = $derived({ izq: rotulos.izquierda, centro: rotulos.centro, der: rotulos.derecha });
	const TOPE = 80;

	const año0 = $derived(Number(serie.meses[0].slice(0, 4)));
	const xs = $derived(serie.meses.map((m) => numeroMes(m, año0)));
	const ult = $derived(xs[xs.length - 1]);

	const total = $derived(estado === 'linea-total');
	const medida = $derived(estado === 'bloques-personal' ? 'per' : 'esp');
	const car = $derived(fs * 0.56); // ancho aproximado de un carácter
	const hueco = $derived(Math.max(...Object.values(NOMBRE).map((n) => n.length)) * car + 10);

	const e = $derived.by(() => {
		const l = zona.left + fs * 2.8;
		const r = zona.right - hueco;
		const t = zona.top + fs * 2 + 6;
		const b = zona.bottom - fs - 8;
		return { l, r, t, b, x: (m) => l + ((m - xs[0] + 0.5) / (ult - xs[0] + 1)) * (r - l), y: (v) => b - (v / TOPE) * (b - t) };
	});

	function trazo(vals) {
		let d = '';
		let abierto = false;
		xs.forEach((m, i) => {
			const v = vals[i];
			if (v == null) {
				abierto = false;
				return;
			}
			d += `${abierto ? 'L' : 'M'}${e.x(m).toFixed(1)},${e.y(v).toFixed(1)}`;
			abierto = true;
		});
		return d;
	}

	// Una banda por cada tramo sin huecos.
	function banda(lo, hi) {
		let d = '';
		let arriba = [];
		let abajo = [];
		const cerrar = () => {
			if (arriba.length) d += `M${arriba.join('L')}L${abajo.reverse().join('L')}Z`;
			arriba = [];
			abajo = [];
		};
		xs.forEach((m, i) => {
			if (lo[i] == null || hi[i] == null) return cerrar();
			arriba.push(`${e.x(m).toFixed(1)},${e.y(hi[i]).toFixed(1)}`);
			abajo.push(`${e.x(m).toFixed(1)},${e.y(lo[i]).toFixed(1)}`);
		});
		cerrar();
		return d;
	}

	const años = $derived.by(() => {
		const out = [];
		for (let a = año0; a <= año0 + Math.floor(ult / 12); a++) out.push({ x: e.x((a - año0) * 12 + 5.5), t: String(a) });
		return out.filter((k) => k.x <= e.r + 2);
	});

	// Nombre de cada bloque al final de su línea, a la altura de su media del último año; si se pisan, se separan.
	const finales = $derived.by(() => {
		const f = BLOQUES.map((b) => ({ b, v: serie.ultimo[b][medida].v, y: e.y(serie.ultimo[b][medida].v) })).sort((p, q) => p.y - q.y);
		const paso = fs * 2 + 5;
		for (let i = 1; i < f.length; i++) if (f[i].y - f[i - 1].y < paso) f[i].y = f[i - 1].y + paso;
		return f;
	});
	const finalesTotal = $derived.by(() => {
		const f = ['per', 'esp'].map((k) => ({ k, v: serie.ultimo.total[k].v, y: e.y(serie.ultimo.total[k].v) }));
		return f;
	});

	const xh = $derived(serie.sin_pregunta.length ? e.x(numeroMes(serie.sin_pregunta[0], año0)) : null);
	const pie = $derived(e.b + fs * 2 + 14);
	const anchoEspana = $derived(rotulos.espana.length * car + 30);
	const apilada = $derived(anchoEspana + rotulos.personal.length * car + 30 > zona.right - zona.left);

	// Globo de cada mes.
	function globoMes(i) {
		const m = mes(serie.meses[i]);
		const cab = m[0].toUpperCase() + m.slice(1);
		const linea = (nombre, d) => `${nombre}: ${porcentaje(d.v[i])} (${decimal(d.lo[i])}–${porcentaje(d.hi[i])})`;
		if (serie.total.esp.v[i] == null) return `${cab}\n${rotulos.hueco}`;
		if (total) {
			return [cab, linea(rotulos.espana, serie.total.esp), linea(rotulos.personal, serie.total.per), `${entero(serie.n[i])} entrevistas en ese barómetro`].join('\n');
		}
		return [cab, medida === 'esp' ? rotulos.espana : rotulos.personal,
			...BLOQUES.map((b) => `${linea(NOMBRE[b], serie.bloques[b][medida])} · ${entero(serie.bloques[b].n[i])}`)].join('\n');
	}
	const columnas = $derived(
		xs.map((m) => ({ a: e.x(m - 0.5), b: e.x(m + 0.5) }))
	);
</script>

<svg class="capa" class:oculta={!visible} width={w} height={h} aria-hidden="true">
	<defs>
		<clipPath id="{uid}-rev">
			<rect x={e.l - 2} y={e.t - 30} width={Math.max(0, (e.r - e.l) * revelado + 4)} height={e.b - e.t + 60} />
		</clipPath>
	</defs>

	<!-- Leyenda: la medida o las dos medidas -->
	<g class="cambia" class:oculta={!total && medida !== 'esp'}>
		<line class="linea esp" x1={zona.left} x2={zona.left + 18} y1={zona.top} y2={zona.top} />
		<text class="r fuerte" x={zona.left + 24} y={zona.top + fs * 0.35} font-size={fs}>{rotulos.espana}</text>
	</g>
	<g class="cambia" class:oculta={!total && medida !== 'per'}
		transform="translate({total && !apilada ? anchoEspana : 0}, {total && apilada ? fs + 5 : 0})">
		<line class="linea per" x1={zona.left} x2={zona.left + 18} y1={zona.top} y2={zona.top} />
		<text class="r fuerte" x={zona.left + 24} y={zona.top + fs * 0.35} font-size={fs}>{rotulos.personal}</text>
	</g>

	<!-- Ejes -->
	{#each [0, 20, 40, 60, 80] as g}
		<line class="rejilla" x1={e.l} x2={e.r} y1={e.y(g)} y2={e.y(g)} />
		<text class="r" x={e.l - 6} y={e.y(g) + fs * 0.35} text-anchor="end" font-size={fs}>{g}{g === TOPE ? ' %' : ''}</text>
	{/each}
	{#each años as k}
		<text class="r" x={k.x} y={e.b + fs + 6} text-anchor="middle" font-size={fs}>{k.t}</text>
	{/each}

	<!-- Todos los entrevistados: las dos medidas -->
	<g class="cambia" class:oculta={!total}>
		<g clip-path="url(#{uid}-rev)">
			<path class="banda per" d={banda(serie.total.per.lo, serie.total.per.hi)} />
			<path class="banda esp" d={banda(serie.total.esp.lo, serie.total.esp.hi)} />
			<path class="linea per" d={trazo(serie.total.per.v)} />
			<path class="linea esp" d={trazo(serie.total.esp.v)} />
		</g>
		<g class="cambia" class:oculta={revelado < 0.98}>
			{#each finalesTotal as f}
				<text class="r fuerte {f.k}" x={e.r + 6} y={f.y + fs * 0.35} font-size={fs * 1.1}>{porcentaje(f.v, 0)}</text>
			{/each}
		</g>
	</g>

	<!-- Por bloques: una medida, tres líneas -->
	{#each ['esp', 'per'] as k}
		<g class="cambia" class:oculta={total || medida !== k}>
			{#each BLOQUES as b}
				<path class="banda {k} {b}" d={banda(serie.bloques[b][k].lo, serie.bloques[b][k].hi)} />
			{/each}
			{#each BLOQUES as b}
				<path class="linea {k} {b}" d={trazo(serie.bloques[b][k].v)} />
			{/each}
		</g>
	{/each}
	<g class="cambia" class:oculta={total}>
		{#each finales as f (f.b)}
			<text class="r fuerte" x={e.r + 6} y={f.y} font-size={fs}>{NOMBRE[f.b]}</text>
			<text class="r fuerte {medida}" x={e.r + 6} y={f.y + fs + 2} font-size={fs}>{porcentaje(f.v, 0)}</text>
		{/each}
	</g>

	<!-- Columnas de los globos -->
	{#each columnas as col, i}
		<rect class="columna" x={col.a} y={e.t - 6} width={Math.max(0, col.b - col.a)} height={e.b - e.t + 6} data-globo={globoMes(i)} />
	{/each}

	<!-- Mes sin preguntas y nota del último año -->
	{#if xh != null}
		<line class="hueco" x1={xh} x2={xh} y1={e.t} y2={e.b} />
		<circle class="aviso" cx={xh} cy={e.t} r={fs * 0.4} />
	{/if}
	<g class="cambia" class:oculta={revelado < 0.98}>
		{#if xh != null}
			<circle class="aviso" cx={e.l + fs * 0.4} cy={pie - fs * 0.35} r={fs * 0.4} />
		{/if}
		{#each partir(total ? rotulos.hueco : `${rotulos.hueco}. ${rotulos.media_final}`, Math.floor((zona.right - e.l - fs * 1.5) / car)) as l, i}
			<text class="r" x={e.l + fs * 1.3} y={pie + i * (fs + 3)} font-size={fs}>{l}</text>
		{/each}
	</g>
</svg>

<style>
	.capa {
		position: absolute;
		inset: 0;
		transition: opacity 0.6s;
	}

	.cambia {
		transition: opacity 0.5s;
	}

	.oculta {
		opacity: 0;
		pointer-events: none;
	}

	.columna {
		fill: var(--raya);
		fill-opacity: 0;
	}

	.columna:hover {
		fill-opacity: 0.4;
	}

	.rejilla {
		stroke: var(--raya);
		stroke-width: 1;
	}

	.linea {
		fill: none;
		stroke-width: 2.2;
		stroke-linejoin: round;
		stroke-linecap: round;
	}

	.linea.esp {
		stroke: var(--teja);
	}

	.linea.per {
		stroke: var(--azul);
		stroke-dasharray: 5 3;
	}

	.banda.esp {
		fill: var(--banda-teja);
	}

	.banda.per {
		fill: var(--banda-azul);
	}

	/* Los tres bloques: el mismo color, de más a menos intenso. */
	.linea.centro {
		stroke-opacity: 0.6;
		stroke-width: 1.9;
	}

	.linea.der {
		stroke-opacity: 0.36;
		stroke-width: 1.9;
	}

	.banda.izq {
		fill-opacity: 0.7;
	}

	.banda.centro,
	.banda.der {
		fill-opacity: 0.4;
	}

	text.esp {
		fill: var(--teja);
	}

	text.per {
		fill: var(--azul);
	}

	.hueco {
		stroke: var(--tinta-3);
		stroke-dasharray: 2 3;
	}

	.aviso {
		fill: var(--papel);
		stroke: var(--tinta);
		stroke-width: 1.4;
	}
</style>
