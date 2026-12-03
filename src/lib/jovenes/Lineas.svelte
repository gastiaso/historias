<!--
	Líneas por semestres o por años (lo que dibujan lo decide vistas.js). Cada línea lleva su banda de margen, sus
	marcas (punto lleno, anillo o cuadrado) y su nombre al final; la distancia entre dos líneas se rellena en teja.
	Opcional: el punto medio de la escala, la marca de los cambios de método, el último tramo discontinuo y un salto
	(vista.salto: las líneas, sus bandas y la distancia se cortan después de ese punto, como en un cambio de modo).
	La primera vez que aparece la serie se dibuja con el scroll (revelado, de 0 a 1).
-->
<script>
	import { partir } from '$lib/graficos/comun.js';

	let { w, h, zona, fs, visible, vista, revelado = 1 } = $props();

	const uid = $props.id();
	const car = $derived(fs * 0.56);
	const N = $derived(vista.x.length);
	const R = $derived(fs * 0.36);
	const Rr = $derived(fs * 0.4); // medio lado de los rombos
	const lh = $derived(fs + 3);

	// Nombre y valor al final de cada línea (el nombre, partido en líneas cortas).
	const textosFinales = $derived(
		vista.lineas.map((l) => ({ id: l.id, clase: l.clase, v: l.final.v, filas: [...partir(l.nombre, 12), l.final.t] }))
	);
	const hueco = $derived(Math.max(...textosFinales.flatMap((f) => f.filas.map((s) => s.length))) * car + 18);

	// La leyenda, en tantas líneas como haga falta.
	const leyenda = $derived.by(() => {
		let x = 0;
		let y = 0;
		const items = vista.leyenda.map((l) => {
			const ancho = l.t.length * car + 30;
			if (x > 0 && x + ancho > zona.right - zona.left) {
				x = 0;
				y += fs + 6;
			}
			const p = { ...l, x, y };
			x += ancho + 6;
			return p;
		});
		return { alto: items.length ? y + fs + 8 : 0, items };
	});

	const e = $derived.by(() => {
		const l = zona.left + fs * 2.4;
		const r = zona.right - hueco;
		const t = zona.top + leyenda.alto + (vista.titulo || vista.ejes ? fs + 10 : 4);
		const b = zona.bottom - fs - 8;
		const [d0, d1] = vista.dominio;
		return { l, r, t, b, x: (i) => l + ((i + 0.5) / N) * (r - l), y: (v) => b - ((v - d0) / (d1 - d0)) * (b - t) };
	});

	function trazo(v, desde, hasta) {
		let d = '';
		let abierto = false;
		for (let i = desde; i <= hasta; i++) {
			if (vista.salto != null && i === vista.salto + 1) abierto = false;
			if (v[i] == null) {
				abierto = false;
				continue;
			}
			d += `${abierto ? 'L' : 'M'}${e.x(i).toFixed(1)},${e.y(v[i]).toFixed(1)}`;
			abierto = true;
		}
		return d;
	}
	const corte = $derived(vista.discontinuoDesde ?? N - 1);

	// Tramos que se dibujan seguidos: uno, o dos si hay salto.
	const tramos = $derived(vista.salto != null ? [[0, vista.salto], [vista.salto + 1, N - 1]] : [[0, N - 1]]);

	/** Área entre dos series (arriba y abajo), tramo a tramo. */
	function area(sup, inf) {
		return tramos
			.map(([desde, hasta]) => {
				const arriba = [];
				const abajo = [];
				for (let i = desde; i <= hasta; i++) {
					if (sup[i] == null || inf[i] == null) continue;
					arriba.push(`${e.x(i).toFixed(1)},${e.y(sup[i]).toFixed(1)}`);
					abajo.push(`${e.x(i).toFixed(1)},${e.y(inf[i]).toFixed(1)}`);
				}
				return arriba.length ? `M${arriba.join('L')}L${abajo.reverse().join('L')}Z` : '';
			})
			.join('');
	}
	const banda = (lo, hi) => area(hi, lo);

	// Relleno entre dos líneas: la distancia.
	const relleno = $derived.by(() => {
		if (!vista.distancia) return '';
		const [a, b] = vista.distancia.map((id) => vista.lineas.find((l) => l.id === id));
		return area(a.v, b.v);
	});

	// Nombres al final, a la altura de su valor; si se pisan, se separan.
	const finales = $derived.by(() => {
		const f = textosFinales.map((t) => ({ ...t, y: e.y(t.v) - ((t.filas.length - 1) * lh) / 2 })).sort((p, q) => p.y - q.y);
		for (let i = 1; i < f.length; i++) {
			const min = f[i - 1].y + f[i - 1].filas.length * lh + 4;
			if (f[i].y < min) f[i].y = min;
		}
		return f;
	});

	const xm = $derived(vista.metodo ? (e.x(vista.metodo.entre) + e.x(vista.metodo.entre + 1)) / 2 : null);
	const pie = $derived(e.b + fs * 2 + 14);
	const notas = $derived.by(() => {
		const ancho = Math.floor((zona.right - zona.left - fs * 1.4) / car);
		let y = pie;
		return vista.notas.map((n) => {
			const lineas = partir(n.t, ancho);
			const out = { ...n, lineas, y };
			y += lineas.length * lh + 3;
			return out;
		});
	});
	const columnas = $derived(Array.from({ length: N }, (_, i) => ({ a: e.x(i - 0.5), b: e.x(i + 0.5) })));
</script>

<svg class="capa" class:oculta={!visible} width={w} height={h} aria-hidden="true">
	<defs>
		<clipPath id="{uid}-rev">
			<rect x={e.l - 8} y={0} width={Math.max(0, (e.r - e.l) * revelado + 16)} height={h} />
		</clipPath>
	</defs>

	{#key vista.id}
		<g class="entra">
			<!-- Leyenda -->
			{#each leyenda.items as l}
				<g transform="translate({zona.left + l.x}, {zona.top + l.y})">
					{#if l.forma === 'distancia'}
						<rect class="relleno" x="0" y={-fs * 0.45} width="18" height={fs * 0.9} />
					{:else if l.forma === 'preelectoral'}
						<rect class="rombo" x={9 - Rr} y={-Rr} width={Rr * 2} height={Rr * 2} transform="rotate(45 9 0)" />
					{:else}
						<line class="referencia" x1="0" x2="18" y1="0" y2="0" />
					{/if}
					<text class="r fuerte" x="24" y={fs * 0.35} font-size={fs}>{l.t}</text>
				</g>
			{/each}

			<!-- Ejes -->
			{#if vista.titulo}
				<text class="r fuerte" x={zona.left} y={e.t - 10} font-size={fs}>{vista.titulo}</text>
			{:else if vista.ejes}
				<text class="r" x={zona.left} y={e.t - 10} font-size={fs}>↑ {vista.ejes.arriba}</text>
			{/if}
			{#each vista.ticks as g, k}
				<line class="rejilla" x1={e.l} x2={e.r} y1={e.y(g)} y2={e.y(g)} />
				<text class="r" x={e.l - 6} y={e.y(g) + fs * 0.35} text-anchor="end" font-size={fs}
					>{vista.formato(g)}{k === vista.ticks.length - 1 ? (vista.unidad ?? '') : ''}</text>
			{/each}
			{#if vista.ejes}
				<text class="r" x={e.l + 4} y={e.b - 5} font-size={fs}>↓ {vista.ejes.abajo}</text>
			{/if}
			{#if vista.referencia != null}
				<line class="referencia" x1={e.l} x2={e.r} y1={e.y(vista.referencia)} y2={e.y(vista.referencia)} />
			{/if}
			{#each vista.etiquetasX as k}
				<text class="r" x={e.x(k.pos)} y={e.b + fs + 6} text-anchor="middle" font-size={fs}>{k.t}</text>
			{/each}

			<!-- Cambios de método: una marca entre dos semestres -->
			{#if xm != null}
				<line class="metodo" x1={xm} x2={xm} y1={e.t} y2={e.b} />
				<circle class="aviso" cx={xm} cy={e.t} r={fs * 0.4} />
			{/if}

			<g clip-path="url(#{uid}-rev)">
				{#if vista.distancia}
					<path class="relleno" d={relleno} />
				{/if}
				{#each vista.lineas as l (l.id)}
					{#if l.banda}
						<path class="banda {l.clase}" d={banda(l.lo, l.hi)} />
					{/if}
				{/each}
				{#each vista.lineas as l (l.id)}
					<path class="linea {l.clase}" d={trazo(l.v, 0, corte)} />
					{#if corte < N - 1}
						<path class="linea discontinua {l.clase}" d={trazo(l.v, corte, N - 1)} />
					{/if}
					{#if l.forma}
						{#each l.v as v, i}
							{#if v != null}
								{#if l.forma === 'cuadro'}
									<rect class="marca cuadro {l.clase}" class:hueca={i > corte} x={e.x(i) - R} y={e.y(v) - R} width={R * 2} height={R * 2} />
								{:else}
									<circle class="marca {l.forma} {l.clase}" class:hueca={i > corte} cx={e.x(i)} cy={e.y(v)} r={R} />
								{/if}
							{/if}
						{/each}
					{/if}
				{/each}
			</g>

			<!-- Nombre y valor al final de cada línea -->
			<g class="cambia" class:oculta={revelado < 0.98}>
				{#each finales as f (f.id)}
					{#each f.filas as t, k}
						<text class="r" class:fuerte={k < f.filas.length - 1} class:valor={k === f.filas.length - 1}
							x={e.r + 14} y={f.y + k * lh + fs * 0.35} font-size={fs}>{t}</text>
					{/each}
				{/each}
			</g>

			<!-- Columnas de los globos -->
			{#each columnas as col, i}
				<rect class="columna" x={col.a} y={e.t - 6} width={Math.max(0, col.b - col.a)} height={Math.max(0, e.b - e.t + 6)} data-globo={vista.globo(i)} />
			{/each}

			<!-- Contraste: otras encuestas, en rombos (lleno, ellos; hueco, ellas), con su distancia en teja -->
			<g class="cambia" class:oculta={revelado < 0.98}>
				{#each vista.extras ?? [] as x}
					{@const ys = x.marcas.map((m) => e.y(m.v))}
					<line class="union-extra" x1={e.x(x.pos)} x2={e.x(x.pos)} y1={Math.min(...ys)} y2={Math.max(...ys)} />
					{#each x.marcas as m}
						<rect class="rombo" class:hueco={!m.lleno} x={e.x(x.pos) - Rr} y={e.y(m.v) - Rr} width={Rr * 2} height={Rr * 2}
							transform="rotate(45 {e.x(x.pos)} {e.y(m.v)})" data-globo={m.g} />
					{/each}
				{/each}
			</g>

			<!-- Notas al pie -->
			<g class="cambia" class:oculta={revelado < 0.98}>
				{#each notas as n}
					{#if n.icono === 'aviso'}
						<circle class="aviso" cx={zona.left + fs * 0.4} cy={n.y - fs * 0.35} r={fs * 0.4} />
					{:else if n.icono === 'discontinuo'}
						<line class="linea discontinua tinta" x1={zona.left} x2={zona.left + fs} y1={n.y - fs * 0.35} y2={n.y - fs * 0.35} />
					{/if}
					{#each n.lineas as t, k}
						<text class="r" x={zona.left + (n.icono ? fs * 1.4 : 0)} y={n.y + k * lh} font-size={fs}>{t}</text>
					{/each}
				{/each}
			</g>
		</g>
	{/key}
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

	.entra {
		animation: entra 0.5s;
	}

	@keyframes entra {
		from {
			opacity: 0;
		}
	}

	.columna {
		fill: var(--raya);
		fill-opacity: 0;
	}

	.columna:hover {
		fill-opacity: 0.35;
	}

	.rejilla {
		stroke: var(--raya);
		stroke-width: 1;
	}

	.referencia {
		stroke: var(--tinta-3);
		stroke-width: 1;
		stroke-dasharray: 4 3;
	}

	.metodo {
		stroke: var(--tinta-3);
		stroke-dasharray: 2 3;
	}

	.aviso {
		fill: var(--papel);
		stroke: var(--tinta);
		stroke-width: 1.4;
	}

	.rombo {
		fill: var(--tinta);
		stroke: var(--papel);
		stroke-width: 1;
	}

	.rombo.hueco {
		fill: var(--papel);
		stroke: var(--tinta);
		stroke-width: 1.6;
	}

	.union-extra {
		stroke: var(--teja);
		stroke-width: 3;
		stroke-linecap: round;
	}

	.relleno {
		fill: var(--banda-teja);
	}

	.linea {
		fill: none;
		stroke-width: 2.2;
		stroke-linejoin: round;
		stroke-linecap: round;
	}

	.discontinua {
		stroke-dasharray: 4 4;
	}

	.tinta {
		--c: var(--tinta);
	}

	.azul {
		--c: var(--azul);
	}

	.gris {
		--c: var(--tinta-3);
	}

	.linea.tinta,
	.linea.azul {
		stroke: var(--c);
	}

	.linea.gris {
		stroke: var(--c);
		stroke-width: 1.4;
		stroke-opacity: 0.55;
	}

	.banda {
		fill: var(--c);
		fill-opacity: 0.07;
	}

	.marca.lleno,
	.marca.cuadro {
		fill: var(--c);
		stroke: var(--papel);
		stroke-width: 1;
	}

	.marca.anillo {
		fill: var(--papel);
		stroke: var(--c);
		stroke-width: 1.6;
	}

	.marca.hueca {
		fill: var(--papel);
		stroke: var(--c);
		stroke-width: 1.4;
	}

	text.valor {
		font-weight: 600;
		fill: var(--tinta-2);
	}
</style>
