# Przetwarzanie tekstu przez Ollama

## Opis

Skrypt `main.py` przetwarza plik `dane/input.md` przez API Ollama, dzieląc go na mniejsze fragmenty (~4000 znaków) i wysyłając każdy fragment do modelu LLM z promptem z pliku `dane/prompt.txt`.



## Jak działa skrypt

1. **Wczytuje** prompt z `dane/prompt.txt`
2. **Wczytuje** tekst do przetworzenia z `dane/input.md`
3. **Dzieli** tekst na fragmenty po ~4000 znaków (dzieli po znakach nowej linii)
4. **Wysyła** każdy fragment do Ollama API z promptem
5. **Zapisuje** wynik każdego fragmentu do `output/chunk_001.md`, `output/chunk_002.md`, itd.
6. **Łączy** wszystkie wyniki w `output/final_output.md`

## Uruchomienie

```powershell
python main.py
```

lub jeśli używasz środowiska wirtualnego:

```powershell
.venv\Scripts\python.exe main.py
```

## Wymagania

- Python 3.x
- Biblioteka `requests` (już zainstalowana)
- Uruchomiony serwer Ollama na `localhost:11434`
- Model np. `qwen2.5:7b` dostępny w Ollama

## Struktura katalogów

```
python/
├── main.py          # Główny skrypt
├── dane/
│   ├── input.md     # Tekst wejściowy
│   └── prompt.txt   # Prompt dla LLM
└── output/          # Wyjście
    ├── chunk_001.md # Wynik dla fragmentu 1
    ├── chunk_002.md # Wynik dla fragmentu 2
    ├── ...
    └── final_output.md # Połączone wyniki
```

## Uwagi

- Fragmenty pośrednie (`chunk_*.md`) **nie są usuwane** po przetworzeniu
- Skrypt dzieli tekst po znakach nowej linii, aby zachować integralność akapitów
- Każdy fragment jest wysyłany oddzielnie do API Ollama
