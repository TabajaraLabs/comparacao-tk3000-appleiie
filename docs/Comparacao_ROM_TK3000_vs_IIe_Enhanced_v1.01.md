# Comparação das ROMs do TK3000 //e com as do Apple //e Enhanced

Versão 1.01 — 20/12/2026 — Tabajara Labs

Pasta analisada: `Documents/Claude/Apple II/Comparacao rom tk3000/tk3000` (7 arquivos). Referência: ROMs do Apple IIe Enhanced da Árvore do Conhecimento (`APPLE II ROMS/APPLE IIe`: CD 342-0304-A, EF 342-0303-A, vídeo 342-0265-A, teclado 342-0132-C, Disk II P5A/P6A). Ferramentas: Python 3 (comparação byte a byte e glifo a glifo) e o esquema redesenhado do repositório TK3000 (Clemar Folly Jr.), também na Árvore.

## 1. Resposta curta

1. **O TK3000 tem MouseText.** A ROM de caracteres (`tk3000.f7`) contém os 32 glifos MouseText nas posições $40–$5F do conjunto alternativo, e 24 deles são **idênticos** aos da ROM Enhanced da Apple. Apenas 8 foram redesenhados de leve ($40, $41, $43, $44, $46, $47, $4F, $50).
2. **O que atrapalha é o modo acentuado (tecla |Mode|).** Nesse modo, os glifos $5B, $5C, $5D e $5F (e outros códigos, veja a seção 4) viram letras acentuadas. Em programas que usam MouseText nesses códigos, aparecem acentos no lugar dos símbolos.
3. **A ROM principal (CD+EF) é o Enhanced reescrito**: mesmas rotinas e mesmos endereços, com mensagens em português, instruções trocadas de ordem, uso de `STZ` e rotina de autoteste própria. O firmware de 80 colunas ($C300–$C4FF) é byte a byte igual ao da Apple.
4. **O teclado é outro sistema**: um Z80 com a ROM `tk3000.e13` (8K, © 1985 Microdigital) que faz teclado programável, acentos, Dvorak e expansão de comandos BASIC. A ROM `342-0132-c.e12` é igual à do IIe, mas só serve ao modo "Apple".

## 2. Arquivos recebidos

| Arquivo | Tamanho | O que é | Comparação com a Apple |
|---|---|---|---|
| `tk3000.f4f6` | 16K | ROM principal $C000–$FFFF (CD+EF) | 2391 bytes diferentes do Enhanced (14,6%); 6031 do Un-enhanced |
| `tk3000.f7` | 8K | ROM de caracteres (27C64, posição F7) | 4 blocos de 2K; ver seção 4 |
| `tk3000.e13` | 8K | ROM do **Z80** do teclado (posição E13) | Sem equivalente na Apple |
| `sc01a.bin` | 512 | PROM bipolar, 139 valores distintos, linhas de 4 bytes (a450 a0f0 e000 0003…) | Sem equivalente; função não determinada |
| `342-0132-c.e12` | 2K | ROM do codificador de teclado | **Idêntica** à Apple 342-0132-C (0 diferenças) |
| `341-0027-a.p5` | 256 | PROM de boot do Disk II (P5A) | **Idêntica** à Apple P5A |
| `341-0028-a.rom` | 256 | PROM sequenciadora do Disk II (P6A) | 186 bytes diferentes do arquivo "DISK II P6A" da Árvore (provável outro dump ou revisão; não analisado) |

## 3. ROM principal (CD+EF)

### 3.1 Mapa por página

- Idênticas ao Enhanced: $C3xx, $C4xx, $CExx (firmware de 80 colunas e rotinas auxiliares), $D0xx e $D1xx.
- $C000–$C0FF: preenchido com $FF no TK3000 (na Apple é $00); é área de I/O, sem efeito.
- $C100–$C2FF, $C5xx, $C8xx–$CFxx: poucos bytes diferentes (5 a 25 por página).
- $C603–$C7FF: **diferente** (509 bytes): é o autoteste. Na Apple aparece o texto "RAM ZP MMU IOU System OK"; no TK3000 o texto é "OK:RAM PR.+AUX." e a lógica é outra.
- $D2xx–$FFxx (Applesoft e Monitor): de 4 a 120 bytes diferentes por página, com pico em $D2xx (mensagens de erro).
- Vetores RESET/NMI/IRQ ($FFFA–$FFFF) e bytes de identificação do IIe Enhanced ($FBB3=$06, $FBC0=$E0) **iguais**: o software que detecta o IIe Enhanced reconhece o TK3000 como tal.

### 3.2 Mensagens em português

O Applesoft do TK3000 traduz as mensagens de erro: `SINTAX`, `NEXT SEM FOR`, `RETURN SEM GOSUB`, `FALTA DADOS`, `VALOR ILEGAL`, `ESTOURO`, `SEM MEMORIA`, `COMANDO INEXISTE`, `INDICE ILEGAL`, `REDIM ARRAY`, `DIVISAO POR ZERO`, `COMANDO ILEGAL`, `INCOMPATIVEL`, `STRING LONGO`, `FORMULA COMPLEXA`, `NAO CONTINUA`, `FUNCAO INEXISTE`, `ERRO`, `EM`, `PAROU` (no lugar de BREAK), `EXTRA IGNORADO`, `REDIGITE`. A tela de abertura diz "TK3000//e" no lugar de "Apple //e" (endereço $FF05). As palavras-chave BASIC continuam em inglês.

### 3.3 Reescrita do código

Os muitos blocos de 4 bytes diferentes em $D4xx–$FFxx são, em sua maioria, **instruções independentes trocadas de ordem**, sem mudar o resultado. Exemplos:

| Endereço | Apple Enhanced | TK3000 |
|---|---|---|
| $D42C | `A9 50 A0 D3` (LDA #$50 / LDY #$D3) | `A0 D3 A9 50` |
| $D444 | `86 B8 84 B9` (STX $B8 / STY $B9) | `84 B9 86 B8` |
| $E04F | `A9 00 85 14` (LDA #0 / STA $14) | `64 14 EA EA` (**STZ $14** / NOP NOP) |
| $F83C | `A9 00 85 30` | `64 30 A9 00` |

O uso de `STZ` (opcode do 65C02) mostra que o TK3000 usa a CPU 65C02, como o Enhanced. A reordenação parece ter sido feita de propósito para a ROM não ser cópia bit a bit da Apple (hipótese; nada na documentação consultada confirma). As rotinas, os pontos de entrada e os soft switches ($C00E/$C00F ALTCHARSET, $C001 80STORE, $C01E RDALTCH) aparecem **nos mesmos endereços** nas duas ROMs.

## 4. ROM de caracteres (MouseText)

### 4.1 Estrutura

A `tk3000.f7` é uma 27C64 (8K). Pelo esquema redesenhado, as linhas de endereço são: A0–A2 = linha do caractere (SEGA, SEGB, VC), A3–A8 = VID0–VID5, A9 e A10 = /RA9 e /RA10 (vêm da IOU, que decide inverso/flash/normal e ALTCHARSET), **A11 = saída de uma lógica com flip-flop (UF11, UF10, UE10, UE11A)** e **A12 = /GR**. Divisão por blocos de 2K (256 glifos de 8 bytes):

| Bloco | Endereços | Comparação com a Apple 342-0265-A |
|---|---|---|
| 0 | $0000–$07FF | Conjunto alternativo (com MouseText) no modo acentuado: 224 de 256 glifos iguais ao conjunto 0 da Apple |
| 1 | $0800–$0FFF | Conjunto alternativo normal: 248 de 256 iguais ao conjunto 0 da Apple (diferem só os 8 glifos MouseText citados) |
| 2 | $1000–$17FF | Variante dos padrões do conjunto 1 da Apple: só 36 de 256 iguais |
| 3 | $1800–$1FFF | **256 de 256 iguais** ao conjunto 1 da Apple |

Inferência a partir do esquema (não testada em placa): como A12 é /GR, os blocos 2 e 3 seriam usados com o sinal /GR ativo (modo gráfico) e os blocos 0 e 1 em texto. A diferença entre bloco 0 e bloco 1 (e entre 2 e 3) é decidida pelo flip-flop UE11A (74LS74) combinado em UF10, UF11 e UE10. É compatível com a escolha "normal × acentuado" da tecla |Mode|, mas não está confirmado: falta traçar o que aciona o clock de UE11A (rede `/~{CLRGAT}`) e ler o código do Z80. Os glifos do bloco 3 (e da Apple, conjunto 1) não parecem letras: são barras e padrões de pontos, coerentes com padrões gráficos.

Observação: nos dados do TK3000 o bit 7 está ligado em muitos glifos. A comparação usou a máscara $7F, porque a matriz de caracteres tem 7 pontos.

### 4.2 Os 8 glifos MouseText redesenhados (bloco 1)

Apple Enhanced (342-0265-A):

```
$40      $41      $43      $44      $46      $47      $4F      $50    
####.##  ####.##  .......  #######  ####...  #######  ..##.##  ##.##..
###.###  ###.###  #.###.#  ######.  #####..  ###..##  ###..##  ##..###
#..#..#  #..#..#  ##.#.##  #####.#  #......  ...####  ##...##  ##...##
.......  .#####.  ###.###  .###.##  .###..#  #######  #......  ......#
......#  .####.#  ###.###  #.#.###  .##....  ...####  ##...##  ##...##
......#  .####.#  ##.#.##  ##.####  ####..#  ##..###  ###..##  ##..###
#......  #.#.##.  #.#.#.#  ##.####  ......#  ###.###  ####.##  ##.####
#..#..#  #..#..#  .......  #######  #.#####  ####...  ....#..  ..#....
```

TK3000 (bloco 1):

```
$40      $41      $43      $44      $46      $47      $4F      $50    
##...##  ##...##  #.....#  #######  ####...  #######  ..##.##  ##.##..
#.....#  #.###.#  #.###.#  ######.  #####..  ###..##  ###..##  ##..###
.......  .#####.  ##...##  #####.#  #......  ...####  ##...##  ##...##
...#...  .##.##.  ###.###  ..##.##  .###..#  #######  #......  ......#
.......  .#####.  ###.###  #.#.###  .##....  ...####  ##...##  ##...##
#.....#  #.###.#  ##.#.##  ##.####  ####..#  ##.####  ###..##  ##..###
##...##  ##...##  #.....#  ##.####  .....##  ###.###  ####.##  ##.####
#######  #######  #.....#  #######  #.#####  ####...  .......  .......
```

$40 e $41 (maçã fechada e aberta) têm outro desenho; os demais mudam só nas linhas inferiores (ex.: $4F e $50 perdem um ponto na última linha). Todos continuam reconhecíveis como MouseText.

### 4.3 Modo acentuado (bloco 0 × bloco 1)

Os códigos que mudam entre os dois modos são: $23 (#), $26 (&), $5B–$5D, $5F, $60, $7B–$7E e as cópias em vídeo normal $9D, $A3, $A6, $C0, $DB–$DD, $DF–$E0, $FB–$FE. **$5B, $5C, $5D e $5F coincidem com MouseText** da Apple. Modo normal (bloco 1):

```
$5B      $5C      $5D      $5F      $23      $26      $60      $7B    
###.###  .......  ##.#.##  .######  ..#.#..  ..#....  ..#....  ...###.
##...##  #######  ##.#.##  .######  ..#.#..  .#.#...  ...#...  ..##...
#.....#  #######  ...#...  .######  .#####.  .#.#...  ....#..  ..##...
.......  #######  #######  .######  ..#.#..  ..#....  .......  .##....
#.....#  #######  ...#...  .######  .#####.  .#.#.#.  .......  ..##...
##...##  #######  ##.#.##  .######  ..#.#..  .#..#..  .......  ..##...
###.###  #######  ##.#.##  .######  ..#.#..  ..##.#.  .......  ...###.
#######  .......  #######  .######  .......  .......  .......  .......
```

Modo acentuado (bloco 0):

```
$5B      $5C      $5D      $5F      $23      $26      $60      $7B    
..###..  ...##..  .......  ..#....  ..###..  ...##..  ....#..  ....#..
.......  ..#..#.  .......  ...#...  .......  ..#..#.  ...#...  ...#...
..###..  ..###..  ..####.  ..###..  ..###..  ..###..  ..###..  .......
.....#.  .....#.  .#.....  .....#.  .#...#.  .#...#.  .#...#.  ..##...
..####.  ..####.  .#.....  ..####.  .#...#.  .#####.  .#####.  ...#...
.#...#.  .#...#.  .#.....  .#...#.  .#...#.  .#.....  .#.....  ...#...
..####.  ..####.  ..####.  ..####.  ..###..  ..####.  ..####.  ..###..
.......  .......  ...#...  .......  .......  .......  .......  .......
```

Os desenhos mostram letras acentuadas do português nessas posições (leitura visual; falta conferir cada glifo contra a tabela do teclado). Resultado prático: com |Mode| ligado e ALTCHARSET ativo, um programa que desenha moldura de janela MouseText mostra letras acentuadas nos códigos $5B–$5D e $5F.

## 5. Por que o TK3000 "parece" não ter MouseText

1. **Modo acentuado ligado**: causa mais provável. Experimento sugerido, com |Mode| desligado, no Applesoft: `POKE 49167,0: HOME: FOR I=0 TO 31: POKE 1024+I,64+I: NEXT` (liga ALTCHARSET e escreve os códigos $40–$5F direto na tela). Devem aparecer os 32 símbolos MouseText. Para voltar: `POKE 49166,0`. Repetir com |Mode| ligado e comparar.
2. **Sem 80 colunas no modelo básico**: o firmware de 80 colunas ($C300) é idêntico ao da Apple, mas o TK3000 básico não tem memória auxiliar. Programas que ligam o MouseText por meio desse firmware (por exemplo com `ESC`) podem não funcionar; o `POKE` direto no soft switch não depende dele.
3. **Hardware**: a IOU clone (MC168310) precisa tratar $C00E/$C00F e gerar /RA9 e /RA10 como a original. Isso não se verifica só pelas ROMs; faltam o teste em placa e a comparação de pinagem.
4. **Glifos redesenhados** ($40, $41 etc.): aparência um pouco diferente, mas presentes.

## 6. Subsistema do teclado (Z80)

- A `tk3000.e13` é a ROM de programa de um **Z80** completo (CPU, RAM e ROM) que **substitui o AY-5-3600** do IIe.
- Conteúdo identificado por inspeção do binário (a análise de instruções fica para a próxima etapa): texto invertido `*1985 COPYRIGHT** MICRODIGITAL ELETRONICA *`; **tabelas de teclado** QWERTY e **Dvorak** (`pfygcr aeoiduhtns qjkxbmwvz`), com camadas normal e shift; tabelas de acentuação; **tabela de palavras-chave Applesoft** em ordem inversa (REUSEMRN, DELETE, RESTORE…), usada para abreviações e macros de comandos.
- As linhas `MODE` e `ACENTO` do conector J17 do teclado acionam indicadores através de resistores de 220 Ω; `/~{ENKBD}` e `/~{KBD}` ligam o teclado à MMU.
- O AppleWin trata a tecla |Mode| do TK3000 como alternância entre modo "Apple ][" e modo de caracteres acentuados (usa Scroll Lock para isso) e credita o emulador TK3000e de Fábio Belavenuto (2004).

## 7. Resumo das diferenças

| Item | Igual ao Enhanced | Diferente |
|---|---|---|
| Rotinas do Applesoft/Monitor | Mesmos endereços e funcionamento | Instruções reordenadas, `STZ` |
| Mensagens | | Português; "TK3000//e" |
| Firmware 80 colunas ($C300–$C4FF) | Igual | Hardware sem 80 col no modelo básico |
| Autoteste ($C600–$C7FF) | | Reescrito |
| ROM de caracteres | Padrões gráficos e 24 de 32 glifos MouseText | 8 MouseText redesenhados; modo acentuado; 4 blocos de 2K |
| Teclado | ROM 342-0132-C igual (modo Apple) | Z80 + `tk3000.e13`, Dvorak, macros, acentos |
| Disk II P5A | Igual | P6 (sequenciador) com 186 bytes diferentes (não analisado) |

## 8. Próximos passos sugeridos

1. Desmontar a ROM do Z80 (`tk3000.e13`) e documentar o protocolo com a MMU (portas, handshake, comandos de macro).
2. Traçar no esquema as linhas A11/A12 da ROM de caracteres e confirmar a função do flip-flop UE11A.
3. Comparar as pinagens da MMU e da IOU do TK3000 com as da Apple.
4. Teste em placa do experimento da seção 5.
5. Texto para o site e para o GitHub (em português), com as figuras dos glifos.

## Fontes

- Esquema e PCB redesenhados do TK3000 (repositório TK3000 de Clemar Folly Jr.; cópia em `Microdigital - TK3000IIe/TK3000-main.zip` na Árvore do Conhecimento).
- ROMs da Apple em `APPLE II ROMS/APPLE IIe` (Árvore do Conhecimento).
- Wikipedia: [TK-3000 IIe](https://en.wikipedia.org/wiki/TK-3000_IIe).
- AppleWin, `Keyboard.cpp` (espelho em git.applefritter.com/Apple-2-Tools/AppleWin).
