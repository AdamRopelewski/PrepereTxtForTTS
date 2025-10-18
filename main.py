import requests
import re
from pathlib import Path

# Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen3:8b"
CHUNK_SIZE = 4000  # Characters per chunk

def read_file(filepath):
    """Read file content"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def clean_html_tags(text):
    """
    Remove HTML-like tags from LLM responses (e.g., <think>, </think>, etc.)
    Also removes content between opening and closing tags.
    """
    cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
    # Remove any extra blank lines that might result from tag removal
    cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
    return cleaned.strip()

def split_by_newlines(text, max_size):
    """
    Split text into chunks by newlines, keeping chunks around max_size.
    """
    chunks = []
    lines = text.split('\n')
    current_chunk = []
    current_size = 0
    
    for line in lines:
        line_size = len(line) + 1  # +1 for newline
        
        # If single line is larger than max_size, add it as separate chunk
        if line_size > max_size:
            if current_chunk:
                chunks.append('\n'.join(current_chunk))
                current_chunk = []
                current_size = 0
            chunks.append(line)
            continue
        
        # If adding this line would exceed max_size, save current chunk
        if current_size + line_size > max_size and current_chunk:
            chunks.append('\n'.join(current_chunk))
            current_chunk = [line]
            current_size = line_size
        else:
            current_chunk.append(line)
            current_size += line_size
    
    # Add remaining chunk
    if current_chunk:
        chunks.append('\n'.join(current_chunk))
    
    return chunks

def query_ollama(prompt, text):
    """
    Send query to Ollama API
    """
    url = f"{OLLAMA_BASE_URL}/api/generate"
    
    full_prompt = f"{prompt}\n\n{text}"
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
        "keep_alive": "0"  # Don't keep model in memory to ensure fresh context
    }
    
    try:
        print(f"Sending request to Ollama... (text length: {len(text)} chars)")
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        raw_response = result.get('response', '')
        

        cleaned_response = clean_html_tags(raw_response)
        
        return cleaned_response
    except Exception as e:
        print(f"Error querying Ollama: {e}")
        return f"ERROR: {str(e)}"

def main():
    base_dir = Path(__file__).parent
    dane_dir = base_dir / 'dane'
    output_dir = base_dir / 'output'
    
    output_dir.mkdir(exist_ok=True)
    
    # Read prompt and input
    prompt_path = dane_dir / 'prompt.txt'
    input_path = dane_dir / 'input.md'
    
    print("Reading prompt and input files...")
    prompt = read_file(prompt_path)
    input_text = read_file(input_path)
    
    print(f"Input text length: {len(input_text)} characters")
    
    print(f"Splitting text into chunks of ~{CHUNK_SIZE} characters...")
    chunks = split_by_newlines(input_text, CHUNK_SIZE)
    print(f"Created {len(chunks)} chunks")
    
    # Process each chunk
    chunk_outputs = []
    for i, chunk in enumerate(chunks, 1):
        print(f"\nProcessing chunk {i}/{len(chunks)} ({len(chunk)} chars)...")
        
        result = query_ollama(prompt, chunk)
        
        # Save chunk output
        chunk_output_path = output_dir / f'chunk_{i:03d}.md'
        with open(chunk_output_path, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"Saved chunk output to: {chunk_output_path}")
        
        chunk_outputs.append(result)
    
    # Combine all chunks into final output
    print("\nCombining all chunks into final output...")
    final_output = '\n\n'.join(chunk_outputs)
    
    final_output_path = output_dir / 'final_output.md'
    with open(final_output_path, 'w', encoding='utf-8') as f:
        f.write(final_output)
    
    print(f"\nDone! Final output saved to: {final_output_path}")
    print(f"Total chunks processed: {len(chunks)}")
    print(f"Final output length: {len(final_output)} characters")

if __name__ == "__main__":
    main()
