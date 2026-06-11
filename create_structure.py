#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import re

def sanitize_folder_name(name):
    """
    Remove caracteres inválidos para nomes de pastas no Windows/Linux/macOS.
    Substitui por '_' quando necessário.
    """
    # Caracteres proibidos no Windows: \ / : * ? " < > |
    # Também removemos pontos finais e espaços no início/fim
    forbidden_chars = r'[\\/:*?"<>|]'
    sanitized = re.sub(forbidden_chars, '_', name)
    sanitized = sanitized.strip('. ')
    return sanitized

def extract_uc_pairs(file_path):
    """
    Lê o arquivo e extrai pares (codigo_uc, nome_uc).
    Espera o formato:
        UCxxxxx
        <número_da_ordem>
        <nome_da_uc>\t<carga_horaria>
    """
    pairs = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = [line.rstrip('\n') for line in f if line.strip() != '']
    except FileNotFoundError:
        print(f"Erro: Arquivo '{file_path}' não encontrado.")
        sys.exit(1)
    except Exception as e:
        print(f"Erro ao ler arquivo: {e}")
        sys.exit(1)

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        # Verifica se a linha começa com UC (código da disciplina)
        if re.match(r'^UC\d{5}$', line):
            codigo = line
            # Pula a linha do número da ordem (i+1)
            if i + 2 >= len(lines):
                print(f"Aviso: Formato inesperado para {codigo} - faltando nome.")
                i += 1
                continue
            # Linha do nome e carga horária (separados por TAB)
            name_line = lines[i+2]
            if '\t' in name_line:
                nome = name_line.split('\t')[0].strip()
            else:
                # Caso não haja TAB, assume que a linha inteira é o nome
                nome = name_line.strip()
            # Adiciona o par
            pairs.append((codigo, nome))
            i += 3  # Avança para o próximo código UC
        else:
            # Linha não reconhecida como código UC: avança uma linha
            i += 1

    return pairs

def create_folders(pairs, base_path='.'):
    """
    Cria pastas no formato 'UC##### - Nome' dentro de base_path.
    """
    created = 0
    skipped = 0
    for codigo, nome in pairs:
        nome_limpo = sanitize_folder_name(nome)
        folder_name = f"{codigo} - {nome_limpo}"
        full_path = os.path.join(base_path, folder_name)
        try:
            os.makedirs(full_path, exist_ok=True)
            print(f"Criada: {folder_name}")
            created += 1
        except Exception as e:
            print(f"Erro ao criar '{folder_name}': {e}")
            skipped += 1
    print(f"\nResumo: {created} pastas criadas, {skipped} erros/ignoradas.")

def main():
    # Define o nome padrão do arquivo de entrada
    default_input = "lista_uc.txt"
    
    # Verifica se o usuário passou o nome do arquivo como argumento
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = default_input
        print(f"Nenhum arquivo informado. Usando padrão: '{default_input}'")
    
    # Extrai os pares (código, nome)
    print(f"Lendo arquivo: {input_file}")
    pares = extract_uc_pairs(input_file)
    
    if not pares:
        print("Nenhuma disciplina encontrada. Verifique o formato do arquivo.")
        sys.exit(1)
    
    print(f"Encontradas {len(pares)} disciplinas.")
    # Cria as pastas no diretório atual
    create_folders(pares, base_path='.')
    print("Concluído.")

if __name__ == "__main__":
    main()
