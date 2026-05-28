#!/usr/bin/env python3
"""
PixelChord — Script para adicionar músicas
==========================================
Uso:
  python adicionar_musica.py --midi caminho/para/musica.mid --mp3 caminho/para/musica.mp3
                             --titulo "Nome da Música" --artista "Nome do Artista"
                             --tom "G" --nivel 2

Níveis: 1=Fácil, 2=Médio, 3=Difícil

O script vai:
  1. Extrair os acordes do arquivo MIDI
  2. Salvar em chords/<id>.json
  3. Copiar o MP3 para audio/
  4. Copiar o MIDI para midi/
  5. Atualizar o songs.json
"""

import argparse, json, os, re, shutil, mido
from pathlib import Path

NOTE_NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']

CHORD_TEMPLATES = {
    '':    [0,4,7],
    'm':   [0,3,7],
    '7':   [0,4,7,10],
    'm7':  [0,3,7,10],
    'maj7':[0,4,7,11],
    'dim': [0,3,6],
}

def identify_chord(pcs):
    pc = set(pcs)
    best, best_score = None, 0
    for root in range(12):
        for suffix, intervals in CHORD_TEMPLATES.items():
            tmpl = set((root+i)%12 for i in intervals)
            score = len(pc & tmpl) / len(pc | tmpl) if pc | tmpl else 0
            if score > best_score:
                best_score = score
                best = (NOTE_NAMES[root] + suffix, score)
    return best

def simplify(chord):
    m = re.match(r'^([A-G][#b]?)(maj7|maj|m7|7|dim|m)?', chord)
    if not m: return chord
    root, qual = m.group(1), m.group(2) or ''
    if qual in ('maj7','maj'): return root
    return root + qual

def extract_chords(midi_path):
    """Extrai acordes com timestamps de um arquivo MIDI."""
    mid  = mido.MidiFile(midi_path)
    tpb  = mid.ticks_per_beat
    tempo = 500000
    for msg in mid.tracks[0]:
        if msg.type == 'set_tempo':
            tempo = msg.tempo

    def t2s(t): return (t / tpb) * (tempo / 1_000_000)

    # Pega notas de todas as tracks de guitarra (exclui bateria ch9)
    guitar_tracks = []
    for i, track in enumerate(mid.tracks):
        programs = {msg.program for msg in track if msg.type == 'program_change'}
        notes = sum(1 for msg in track if msg.type == 'note_on' and msg.velocity > 0 and msg.channel != 9)
        # Inclui tracks com instrumento de cordas/teclado e pelo menos 10 notas
        if notes > 10 and i > 0:
            guitar_tracks.append(i)
            print(f"  Track {i} '{track.name.strip()}': {notes} notas, programs={programs}")

    all_notes = []
    for track_idx in guitar_tracks[:3]:  # Máx 3 tracks de guitarra
        abs_tick = 0
        active   = {}
        for msg in mid.tracks[track_idx]:
            abs_tick += msg.time
            if msg.type == 'note_on' and msg.velocity > 0 and msg.channel != 9:
                active[msg.note] = abs_tick
            elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                if msg.note in active:
                    s = t2s(active.pop(msg.note))
                    e = t2s(abs_tick)
                    all_notes.append((s, e, msg.note % 12))

    if not all_notes:
        raise ValueError("Nenhuma nota encontrada no MIDI")

    duration = max(e for _,e,_ in all_notes)
    results, prev = [], None
    t = 0.0
    while t < duration:
        pcs = [pc for (s,e,pc) in all_notes if s < t+2 and e > t]
        if len(pcs) >= 3:
            chord, _ = identify_chord(pcs)
            a = simplify(chord)
            if a != prev:
                results.append({'t': round(t, 2), 'a': a})
                prev = a
        t += 1.0

    bpm = round(60_000_000 / tempo, 1)
    return results, bpm, round(duration, 2)


def make_id(titulo, artista):
    """Gera um ID de arquivo a partir do título e artista."""
    raw = f"{artista}-{titulo}".lower()
    raw = re.sub(r'[àáâãä]','a', raw)
    raw = re.sub(r'[èéêë]','e', raw)
    raw = re.sub(r'[ìíîï]','i', raw)
    raw = re.sub(r'[òóôõö]','o', raw)
    raw = re.sub(r'[ùúûü]','u', raw)
    raw = re.sub(r'[ç]','c', raw)
    raw = re.sub(r'[^a-z0-9]+','-', raw)
    return raw.strip('-')


def main():
    parser = argparse.ArgumentParser(description='Adiciona uma música ao PixelChord')
    parser.add_argument('--midi',    required=True,  help='Caminho para o arquivo .mid')
    parser.add_argument('--mp3',     required=True,  help='Caminho para o arquivo .mp3')
    parser.add_argument('--titulo',  required=True,  help='Título da música')
    parser.add_argument('--artista', required=True,  help='Nome do artista')
    parser.add_argument('--tom',     default='?',    help='Tom da música (ex: G, Am)')
    parser.add_argument('--nivel',   type=int, default=2, choices=[1,2,3],
                        help='Dificuldade: 1=Fácil 2=Médio 3=Difícil')

    args   = parser.parse_args()
    base   = Path(__file__).parent  # pasta do script = raiz do projeto

    song_id = make_id(args.titulo, args.artista)
    print(f"\n🎸 Adicionando: {args.titulo} — {args.artista}")
    print(f"   ID: {song_id}")

    # 1. Extrai acordes
    print("\n⚙️  Extraindo acordes do MIDI...")
    acordes, bpm, duracao = extract_chords(args.midi)
    print(f"   {len(acordes)} acordes detectados | {bpm} BPM | {duracao}s")

    # 2. Copia arquivos
    audio_dest = base / 'audio' / f'{song_id}.mp3'
    midi_dest  = base / 'midi'  / Path(args.midi).name
    (base / 'audio').mkdir(exist_ok=True)
    (base / 'midi').mkdir(exist_ok=True)
    (base / 'chords').mkdir(exist_ok=True)

    shutil.copy2(args.mp3,  audio_dest)
    shutil.copy2(args.midi, midi_dest)
    print(f"   MP3  → audio/{audio_dest.name}")
    print(f"   MIDI → midi/{midi_dest.name}")

    # 3. Salva chords JSON
    chords_data = {
        'id':      song_id,
        'titulo':  args.titulo,
        'artista': args.artista,
        'bpm':     bpm,
        'tom':     args.tom,
        'duracao': duracao,
        'midi':    f'midi/{midi_dest.name}',
        'audio':   f'audio/{audio_dest.name}',
        'acordes': acordes,
    }
    chords_path = base / 'chords' / f'{song_id}.json'
    with open(chords_path, 'w', encoding='utf-8') as f:
        json.dump(chords_data, f, ensure_ascii=False, indent=2)
    print(f"   Acordes → chords/{song_id}.json")

    # 4. Atualiza songs.json
    songs_path = base / 'songs.json'
    songs = []
    if songs_path.exists():
        with open(songs_path, encoding='utf-8') as f:
            songs = json.load(f)

    # Remove entrada antiga se existir
    songs = [s for s in songs if s['id'] != song_id]

    songs.append({
        'id':      song_id,
        'titulo':  args.titulo,
        'artista': args.artista,
        'bpm':     bpm,
        'tom':     args.tom,
        'duracao': duracao,
        'nivel':   args.nivel,
        'audio':   f'audio/{audio_dest.name}',
        'chords':  f'chords/{song_id}.json',
    })

    with open(songs_path, 'w', encoding='utf-8') as f:
        json.dump(songs, f, ensure_ascii=False, indent=2)

    print(f"\n✅ songs.json atualizado — {len(songs)} música(s) no catálogo")
    print(f"\nEstrutura atualizada:")
    print(f"  audio/{audio_dest.name}")
    print(f"  midi/{midi_dest.name}")
    print(f"  chords/{song_id}.json")
    print(f"  songs.json\n")


if __name__ == '__main__':
    main()
