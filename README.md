# Calculadora IPC · CGT Castelló

«Quant hauries de cobrar?»: aplica la inflació acumulada (IPC general de la
província de Castelló, INE) al teu sou des de l'any que tries. És la mateixa
calculadora de l'[Observatori de l'Habitatge](https://github.com/CGTCastello/observatori-habitatge),
separada en una pàgina pròpia, amb fons blanc i sense capçalera, per a poder
inserir-la en altres webs.

- `index.html` — la calculadora (HTML, CSS i JS en un sol fitxer).
- `data/ipc.json` — mitjanes anuals i última dada mensual de l'IPC.
- `scripts/actualitza_ipc.py` — descarrega l'IPC de l'API de l'INE (taula 24081).
- `exemple.html` — pàgina de prova amb la calculadora inserida.

## Actualització automàtica

L'acció de GitHub (`.github/workflows/pages.yml`) s'executa a cada `push` a
`main` i cada dilluns: descarrega l'IPC, guarda `data/ipc.json` si hi ha dada
nova i publica la web a GitHub Pages. També es pot llançar a mà des de la
pestanya *Actions* → *Run workflow*.

Per a actualitzar-la en local:

```bash
python3 scripts/actualitza_ipc.py
```

Primera vegada: a *Settings → Pages* del repositori, posa *Source* a
**GitHub Actions**.

## Inserir-la en una altra web

Enganxa este codi (en WordPress, en un bloc *HTML personalitzat*). L'iframe
s'ajusta sol a l'alçària de la calculadora:

```html
<iframe id="calculadora-ipc" src="https://cgtcastello.github.io/calculadora-ipc/"
  title="Calculadora IPC: quant hauries de cobrar?"
  style="width:100%;border:0;height:520px;display:block" loading="lazy"></iframe>
<script>
  window.addEventListener("message", function (e) {
    if (e.data && e.data.tipus === "calculadora-ipc:alcaria") {
      document.getElementById("calculadora-ipc").style.height = e.data.alcaria + "px";
    }
  });
</script>
```

Si l'editor no deixa posar `<script>`, n'hi ha prou amb l'`iframe` posant-li
una alçària fixa (uns 820px cobrixen el mòbil).
