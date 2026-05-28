# 🎸 PixelChord

Site para aprender violão no estilo pixel art — toca a música enquanto exibe os acordes sincronizados em tempo real, com diagrama do braço do violão.

---

## Estrutura do projeto

```
violao-pixel/
├── index.html                  ← Site completo (single page)
├── songs.json                  ← Catálogo de músicas
├── adicionar_musica.py         ← Script para adicionar novas músicas
├── README.md                   ← Este arquivo
│
├── audio/                      ← Arquivos MP3
│   └── exagerado.mp3
│
├── midi/                       ← Arquivos MIDI originais
│   └── CazuzaExagerado.mid
│
└── chords/                     ← Acordes extraídos por música
    └── cazuza-exagerado.json
```

---

## Como funciona

O site carrega o catálogo a partir do `songs.json`. Quando o usuário clica em uma música:

1. Busca o arquivo `chords/<id>.json` com os acordes e timestamps
2. Carrega o MP3 de `audio/`
3. Toca o áudio e sincroniza os acordes usando `audio.currentTime` como relógio
4. Exibe acorde atual, anterior e próximo com diagrama do braço do violão

### Modos de áudio

| Modo | Como funciona |
|------|--------------|
| 🎸 REAL | Toca o MP3 da música. Áudio fiel ao original |
| 🎮 8-BIT | Sintetiza o MIDI com osciladores via Tone.js. Som estilo videogame |

---

## Deploy no Netlify

1. Faça upload de toda a pasta `violao-pixel/` no Netlify (drag & drop ou via GitHub)
2. Nenhuma configuração extra necessária — é um site 100% estático
3. O site carrega o `songs.json` e os arquivos de acordes via `fetch` normalmente

> **Atenção:** no preview do Claude o site funciona em modo offline (dados embutidos no HTML). No Netlify ele usa os arquivos externos, que é o modo correto de produção.

---

## Adicionando novas músicas

### Pré-requisitos

```bash
pip install mido
```

### Comando

```bash
python adicionar_musica.py \
  --midi caminho/para/musica.mid \
  --mp3  caminho/para/musica.mp3 \
  --titulo  "Nome da Música" \
  --artista "Nome do Artista" \
  --tom   "G" \
  --nivel 2
```

### Parâmetros

| Parâmetro | Obrigatório | Descrição |
|-----------|-------------|-----------|
| `--midi`    | ✅ | Caminho para o arquivo `.mid` |
| `--mp3`     | ✅ | Caminho para o arquivo `.mp3` |
| `--titulo`  | ✅ | Título da música |
| `--artista` | ✅ | Nome do artista ou banda |
| `--tom`     | ❌ | Tom da música (ex: `G`, `Am`, `C`). Padrão: `?` |
| `--nivel`   | ❌ | Dificuldade: `1` Fácil, `2` Médio, `3` Difícil. Padrão: `2` |

### O que o script faz automaticamente

1. Lê o arquivo MIDI e detecta os acordes por janela de tempo (2 segundos)
2. Gera `chords/<id>.json` com os acordes e seus timestamps
3. Copia o MP3 para `audio/<id>.mp3`
4. Copia o MIDI para `midi/<nome-original>.mid`
5. Atualiza `songs.json` com a nova entrada

### Exemplo real

```bash
python adicionar_musica.py \
  --midi   midi/AzaBreanca.mid \
  --mp3    audio/asa-branca.mp3 \
  --titulo  "Asa Branca" \
  --artista "Luiz Gonzaga" \
  --tom   "G" \
  --nivel 1
```

Resultado após rodar o script:

```
audio/asa-branca.mp3
midi/AzaBreanca.mid
chords/luiz-gonzaga-asa-branca.json
songs.json  ← atualizado automaticamente
```

---

## Estrutura dos arquivos de dados

### `songs.json`

Catálogo com todas as músicas disponíveis no site.

```json
[
  {
    "id":      "cazuza-exagerado",
    "titulo":  "Exagerado",
    "artista": "Cazuza / Barão Vermelho",
    "bpm":     138.0,
    "tom":     "G",
    "duracao": 201.49,
    "nivel":   2,
    "audio":   "audio/exagerado.mp3",
    "chords":  "chords/cazuza-exagerado.json"
  }
]
```

### `chords/<id>.json`

Dados completos de uma música, incluindo os acordes com timestamps.

```json
{
  "id":      "cazuza-exagerado",
  "titulo":  "Exagerado",
  "artista": "Cazuza / Barão Vermelho",
  "bpm":     138.0,
  "tom":     "G",
  "duracao": 201.49,
  "midi":    "midi/CazuzaExagerado.mid",
  "audio":   "audio/exagerado.mp3",
  "acordes": [
    { "t": 0.0,  "a": "G" },
    { "t": 1.0,  "a": "C" },
    { "t": 4.0,  "a": "G" },
    { "t": 5.0,  "a": "C" }
  ]
}
```

O campo `t` é o tempo em segundos, `a` é o nome do acorde.

---

## Acordes suportados

O diagrama do braço do violão está disponível para os seguintes acordes:

`C` `Cm` `D` `Dm` `E` `Em` `Em7` `F` `F7` `G` `G7` `A` `Am` `Am7` `B` `Bm` `B7` `C7` `D7` `E7`

> Acordes não mapeados aparecem com `?` no diagrama, mas o nome continua sendo exibido corretamente. Para adicionar novos diagramas, edite o objeto `SHAPES` no `index.html`.

---

## Adicionando diagramas de acordes

No `index.html`, localize o objeto `SHAPES` e adicione o acorde no formato:

```js
const SHAPES = {
  // formato: [corda6, corda5, corda4, corda3, corda2, corda1]
  // -1 = não tocar  |  0 = corda solta  |  N = casa N
  'F#m': [2, 4, 4, 2, 2, 2],
  'E7':  [0, 2, 0, 1, 0, 0],
};
```

---

## Tecnologias utilizadas

| Tecnologia | Uso |
|------------|-----|
| HTML / CSS / JS | Frontend completo, sem framework |
| [Tone.js](https://tonejs.github.io/) v14.8 | Engine 8-bit (síntese MIDI via osciladores) |
| Web Audio API | Manipulação de áudio no modo REAL |
| Canvas API | Renderização pixel art do braço do violão |
| [mido](https://mido.readthedocs.io/) (Python) | Extração de acordes do arquivo MIDI |
| CSS Pixel Art | Scanlines, fontes retro, animações |

---

## Dicas para bons resultados

**Qualidade do MIDI:** arquivos MIDI com tracks de guitarra/violão bem separadas geram detecção de acordes mais precisa. MIDIs de piano tendem a funcionar bem também.

**Qualidade do MP3:** qualquer MP3 funciona. O áudio não é processado — é tocado diretamente pelo browser.

**Sincronização:** os acordes são detectados por janelas de 2 segundos do MIDI. Se a detecção não estiver precisa, é possível editar manualmente o arquivo `chords/<id>.json` e ajustar os timestamps `t` de cada acorde.

**Tom da música:** o campo `tom` no script é apenas informativo (aparece no card da música). Não afeta a detecção de acordes.

---

## Licença

Projeto pessoal — uso livre para fins educacionais.
