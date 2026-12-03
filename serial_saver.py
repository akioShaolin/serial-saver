#!/usr/bin/env python3
"""
serial_saver.py

Lê dados de uma porta COM/serial continuamente.  
No terminal, digite:
  save               -> salva em um arquivo com nome timestamp (ex: data_20251010_093012.txt)
  save nome.txt      -> salva no arquivo nome.txt
  show | dump        -> mostra os últimos 1000 caracteres do buffer
  clear              -> descarta o buffer
  exit | quit | q    -> encerra sem salvar automaticamente

Após salvar, apenas a parte gravada é retirada do buffer.
"""

import threading
import time
import datetime
import argparse
from collections import deque

try:
    import serial
    import serial.tools.list_ports
except ImportError as erro:
    raise SystemExit("Biblioteca 'pyserial' ausente. Instale com: python -m pip install -r requirements.txt") from erro

# Configurações default
READ_SLEEP = 0.05  # intervalo de leitura principal (s)

def list_ports():
    ports = list(serial.tools.list_ports.comports())
    return ports

def choose_port_interactive():
    ports = list_ports()
    if not ports:
        print("Nenhuma porta serial detectada.")
        return None
    print("Portas seriais detectadas:")
    for i, p in enumerate(ports):
        print(f"  [{i}] {p.device} - {p.description}")
    while True:
        sel = input("Escolha o índice da porta (ou 'q' para sair): ").strip()
        if sel.lower() in ('q','quit','exit'):
            return None
        if sel.isdigit() and 0 <= int(sel) < len(ports):
            return ports[int(sel)].device
        print("Seleção inválida.")

class SerialReader(threading.Thread):
    def __init__(self, ser, buffer, stop_event, buffer_lock):
        super().__init__(daemon=True)
        self.ser = ser
        self.buffer = buffer  # deque para evitar realocação excessiva
        self.stop_event = stop_event
        self.buffer_lock = buffer_lock

    def run(self):
        # Lê em loop até stop_event ser setado
        while not self.stop_event.is_set():
            try:
                # lê bytes disponíveis
                waiting = self.ser.in_waiting if hasattr(self.ser, 'in_waiting') else 0
                if waiting:
                    data = self.ser.read(waiting)
                    try:
                        text = data.decode('utf-8', errors='replace')
                    except Exception:
                        # fallback: representar bytes hex
                        text = data.hex()
                    # append ao buffer (deque de strings)
                    with self.buffer_lock:
                        self.buffer.append(text)
                else:
                    # tenta ler um byte para não travar em algumas portas
                    b = self.ser.read(1)
                    if b:
                        try:
                            t = b.decode('utf-8', errors='replace')
                        except Exception:
                            t = b.hex()
                        with self.buffer_lock:
                            self.buffer.append(t)
                time.sleep(READ_SLEEP)
            except serial.SerialException as e:
                print(f"\nErro de comunicação serial: {e}")
                self.stop_event.set()
                break
            except Exception as e:
                # Erro inesperado, mas não mata o programa imediatamente
                print(f"\nErro na thread de leitura: {e}")
                time.sleep(0.5)
        # fim do loop
        # tenta fechar a porta (se ainda aberta)
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
        except Exception:
            pass

def buffer_to_string(buffer):
    # Reúne o texto sem alterar o deque.
    if not buffer:
        return ""
    return "".join(buffer)

def clear_buffer(buffer):
    buffer.clear()

def timestamp_filename(prefix="data", ext="txt"):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"

def main():
    parser = argparse.ArgumentParser(description="Ler porta COM e salvar buffer via comando.")
    parser.add_argument("port", nargs="?", help="Porta serial (ex: COM6 ou /dev/ttyUSB0). Se omitido, será listado.")
    parser.add_argument("baud", nargs="?", type=int, default=115200, help="Baud rate (padrão %(default)s).")
    parser.add_argument("--timeout", type=float, default=0.1, help="Timeout de leitura em segundos (padrão %(default)s).")
    args = parser.parse_args()

    port = args.port
    baud = args.baud

    if not port:
        port = choose_port_interactive()
        if not port:
            print("Nenhuma porta selecionada. Encerrando.")
            return

    try:
        ser = serial.Serial(port=port, baudrate=baud, timeout=args.timeout)
    except serial.SerialException as e:
        print(f"Não foi possível abrir a porta {port}: {e}")
        return

    print(f"Abrindo {port} @ {baud} bps. Aguarde... (Ctrl+C para sair)\n")
    stop_event = threading.Event()
    buffer = deque()  # armazenamento em memória (lista de strings)

    buffer_lock = threading.Lock()
    reader = SerialReader(ser, buffer, stop_event, buffer_lock)
    reader.start()

    try:
        while not stop_event.is_set():
            cmd = input("Comando (save [nome], show, clear, exit): ").strip()
            if not cmd:
                continue
            parts = cmd.split()
            c = parts[0].lower()

            if c == "save":
                if len(parts) >= 2:
                    fname = " ".join(parts[1:])
                else:
                    fname = timestamp_filename("data", "txt")
                with buffer_lock:
                    count = len(buffer)
                    content = buffer_to_string(buffer)
                try:
                    with open(fname, "w", encoding="utf-8", newline="") as f:
                        f.write(content)
                    # A leitura pode continuar durante a gravação. Retire só os blocos salvos.
                    with buffer_lock:
                        for _ in range(count):
                            buffer.popleft()
                    print(f"Salvo: {len(content)} caracteres em '{fname}'.")
                except Exception as e:
                    print(f"Erro ao salvar arquivo: {e}")

            elif c in ("show", "dump"):
                # mostra um resumo do buffer (últimos 1000 chars)
                with buffer_lock:
                    content = buffer_to_string(buffer)
                if not content:
                    print("[buffer vazio]")
                else:
                    preview = content[-1000:]
                    print("---- início do preview (últimos 1000 chars) ----")
                    print(preview)
                    print("---- fim do preview ----")
                    print(f"Tamanho total em memória: {len(content)} caracteres")

            elif c == "clear":
                with buffer_lock:
                    clear_buffer(buffer)
                print("Buffer limpo.")

            elif c in ("exit", "quit", "q"):
                print("Encerrando...")
                stop_event.set()
                break

            else:
                print("Comando não reconhecido. Use: save [nome], show, clear, exit")

    except (KeyboardInterrupt, EOFError):
        print("\nEntrada encerrada.")
    finally:
        stop_event.set()
        reader.join(timeout=2.0)

    if reader.is_alive():
        print("A leitura não terminou dentro da espera de encerramento.")
    else:
        print("Programa finalizado.")

if __name__ == "__main__":
    main()
