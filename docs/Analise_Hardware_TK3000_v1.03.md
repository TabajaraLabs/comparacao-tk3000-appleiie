# Análise do esquema do TK3000 //e (Microdigital, 1986)

**Tabajara Labs — versão 1.03 — 20/12/2026**

*Mudanças da v1.03: (1) a ROM principal UF4 volta a ser descrita como **uma ROM de 16 KB**: a v1.02 tinha "corrigido" isso por engano, a partir do nome do footprint; o dump `tk3000.f4f6` tem exatamente 16384 bytes e junta os dois 8 KB da Apple (CD e EF), então é um único chip; (2) o ROMEN do chip é explicado como saída única que corresponde ao AND dos pinos 19 e 20 da Apple; (3) a seção 5 aponta para as placas adaptadoras (pasta `Adaptadoras_TK3000`).*

> Estudo do hardware do TK3000 //e a partir do esquema redesenhado (KiCad) de Clemar Folly Jr., cruzado com o diagrama de blocos original da Microdigital, com as ROMs da placa e com os documentos do projeto de MMU/IOU em CPLD. Cada afirmação traz uma marca de confiança: **[V]** verificado na netlist ou nos dumps; **[I]** inferido (coerente com os fatos, mas não medido); **[?]** em aberto.

## 1. Resumo

O TK3000 //e é um clone do **Apple IIe Enhanced** com três diferenças de fundo:

1. **Teclado inteligente com Z80.** Um Z80A de 3,58 MHz com ROM própria (8 KB) e 1 KB de RAM varre a matriz do teclado, aplica mapas de teclas (QWERTY, Dvorak, modo acentuado), controla os LEDs e entrega o código de tecla ao IOU pelo mesmo caminho que a Apple usa ($C000/$C010). O hardware que o liga ao resto da máquina é pequeno e engenhoso: o Z80 usa o **barramento de endereços como barramento de dados de saída** e as linhas de endereço como linhas de varredura da matriz.
2. **MMU e IOU próprios**, com outra pinagem (GND no pino 20 e +5 V no pino 40, em vez de GND no 1 e +5 V no 25/28 da Apple). Os sinais são quase os mesmos, mas **os chips não são intercambiáveis pino a pino** com os da Apple (seção 5).
3. **Vídeo PAL-M.** Cristal de 14,30244 MHz (4 × 3,575611 MHz), circuito de inversão de fase da cor a cada linha (UE11, UF9, UF10), saída composta (o modulador RF foi retirado no redesenho) e ROM de caracteres de 8 KB com quatro conjuntos, dos quais um é o conjunto acentuado selecionado pela tecla |Mode|.

O resto é Apple IIe de livro: 6502, 64 KB de DRAM (8 × 64K×1), sete slots de 50 vias com o decodificador IOSEL/DEVSEL, o conector auxiliar de 60 vias (J0) com os mesmos sinais do slot auxiliar do IIe, o temporizador de vídeo em PAL16R8 e a lógica de paddles com NE558.

## 2. Fontes e método

| Fonte | Uso |
|---|---|
| `TK3000.kicad_pcb` (repositório TK3000-main, Clemar Folly Jr.; também na Árvore do Conhecimento) | Netlist completa: 33 posições de CI, todos os pinos e redes. Extraída por script (`pcbnets.py`/`netlib.py`). **[V]** quanto ao que está desenhado; o redesenho pode ter erros de transcrição |
| `Apoio/TK3000_DiagramaBlocos_final.svg` | Diagrama de blocos original da Microdigital (rótulos e posições dos CIs) |
| ROMs `tk3000.e13`, `.f4f6`, `.f7`, `sc01a.bin` | Firmware do Z80, ROM principal, ROM de caracteres |
| Projeto "MMU e IOU em CPLD" (tabela de pinos da MMU/IOU da Apple) | Comparação de pinagem |
| PAL do repositório (`PAL_G1`, TMG 341-0170A da Apple) | Comparação do temporizador de vídeo |

**Convenções.** O KiCad escreve os nomes de rede com "/" na frente (rótulo local da folha); isso **não** significa sinal invertido. A inversão (ativo em baixo) aparece como `~{...}` no nome. Os pinos dos CIs seguem a numeração do DIP.

## 3. Mapa de blocos

```
                    +----------+     +--------+     +----------+
   Teclado (J17)--->|  Z80A    |---->| 74LS374|---->| MD0..MD6 |--> barramento de dados
   matriz Y0..Y11   |  UE15    |     | UH11   |     +----------+     (lido em $C000 pela MMU /KBD)
   X0..X7           |  + ROM   |     +--------+
                    |  UE13 8K |---->| 74LS259|--> /KSTRB, /AKD (IOU) ; LEDs ; MODE ; ...
                    |  + RAM   |     | UH12   |
                    |  UF12 1K |     +--------+
                    +----^-----+
                         | INT (acesso a $C010)      +--------+  +--------+
   6502 (UC1) --- MMU (UH4) --- IOU (UH6) --- PAL UG1 (UH8 shift, UH9 latch, ROM UF7) ---> video
        |            |             |
     UF4 ROM 16K   DRAM 8x4164   slots J1..J7, J0 (60 vias), J8 (DE-9 joystick)
```

## 4. Inventário funcional (referências da placa)

| Função | Referências | Componentes |
|---|---|---|
| CPU | UC1 | 6502 (os buffers UE1/UE2 74LS244 isolam o barramento de endereços, controlados por DMA) |
| MMU / IOU | UH4 / UH6 | Chips próprios DIP-40 (seção 5) |
| ROM principal | UF4 | Uma ROM de 16 KB (footprint "ROM_F4-F6"; dump `tk3000.f4f6` com 16384 bytes **[V]**); a Apple usa duas de 8 KB (CD e EF). A MMU entrega um ROMEN único e a lógica externa (UE10, UF9, jumpers X15/X16) o divide em ROMEN1/ROMEN2 pelo A13 |
| RAM | UJ7 | 8 × 64K×1 (DRAM 4164 / NMC3764), 64 KB |
| ROM de caracteres | UF7 | 27C64 (8 KB), quatro conjuntos de 2 KB (seção 7) |
| Vídeo | UG1, UH8, UH9, UH1, UE11, UF9, UF10, UF11 | PAL16R8 (temporizador), 74LS166 (serializador), 74LS374 (latch de vídeo), 74S109 (divisores de clock), flip-flops de fase PAL-M |
| Cristal | Y1, Q4 | 14,30244 MHz; o BF494 (Q4) é o oscilador, que o 74LS125 UF1 (pino 12) bufferiza para a rede /14M **[V]** |
| Teclado inteligente | UE15, UE13, UF12, UH11, UH12, UH13, UC13, UE9 | Z80A, 27C128 (só 8 KB usados), 2 × 2114, 74LS374, 74LS259, 74LS365, 74LS74, 74LS32 |
| Decodificação de slots | UE4, UE5, UE6 | 3 × 74LS138: IOSEL1–7, DEV1–7, C01X/C06X/C07X/STB |
| Paddles e botões | UE7, UE8, J8, J15 | 74LS251 (leitura de botões e saídas dos temporizadores), NE558 (4 temporizadores), DE-9 em lugar do soquete de 16 pinos |
| Buffers de dados | UH10 | 74LS245 (direção vinda da MMU, pino 2) |
| Buffers diversos | UF1 | 74LS125 (R/W, EN80, R/W80, CLKEN, 14M) |
| Fontes | J14 | Conector de 7 vias: +5 V (2 pinos), GND, −5 V, +12 V, −12 V; as cinco tensões entram prontas, a placa só filtra (L1–L3) |
| Saída de vídeo | Q2, Q3, J11–J13 | Q2 (BC558) e Q3 (BC548, seguidor de emissor) misturam sincronismo e vídeo e entregam o composto em J12/J13 **[V]** nas ligações; função **[I]** |
| Cassete / alto-falante | J9, J10, J18, Q5–Q7 | Entrada EAR/MIC e EAR separada (jumper X6); Q6/Q7 amplificam a entrada de cassete até o 74LS251 (UE7.4); Q5 aciona o alto-falante **[I]** |
| Slots | J1–J7, J0 | 50 vias cada; J0 com 60 vias |


## 5. MMU (UH4) e IOU (UH6): diferenças de pinagem

Os dois chips são DIP-40 como os da Apple, mas a pinagem é outra. No TK3000 os dois têm **GND no pino 20 e +5 V no pino 40**. Na Apple, a MMU tem GND no 1 e +5 V no 25; o IOU tem GND no 1 e +5 V no 28. Um chip da Apple colocado no soquete do TK3000 (ou o contrário) seria ligado com a alimentação nos pinos errados. **[V]**

### 5.1 MMU

Colunas: sinal; pino na MMU da Apple; pino na MMU do TK3000 (UH4); observação. Os pinos da Apple vêm da tabela do projeto "MMU e IOU em CPLD".

| Sinal | Apple | TK3000 | Observação |
|---|---:|---:|---|
| GND / +5 V | 1 / 25 | 20 / 40 | Alimentação mudou de lugar |
| A0 | 2 | 18 | |
| A1 | 40 | 17 | |
| A2 | 39 | 16 | |
| A3 | 38 | 21 | |
| A4 | 37 | 22 | |
| A5 | 36 | 23 | |
| A6 | 35 | 24 | |
| A7 | 34 | 25 | |
| A8 | 33 | 26 | |
| A9 | 32 | 27 | |
| A10 | 31 | 28 | |
| A11 | 30 | 29 | |
| A12 | 29 | 31 | |
| A13 | 28 | 32 | |
| A14 | 27 | 33 | |
| A15 | 26 | 34 | |
| PHI0 | 3 | 5 | |
| Q3 | 4 | 7 | |
| PRAS | 5 | 6 | |
| RA0 | 6 | 11 | Saída do multiplexador de endereços da DRAM |
| RA1 | 7 | 15 | RA0–RA7 têm pull-up/resistor de 22 kΩ na placa |
| RA2 | 8 | 14 | |
| RA3 | 9 | 13 | |
| RA4 | 10 | 12 | |
| RA5 | 11 | 10 | |
| RA6 | 12 | 9 | |
| RA7 | 13 | 8 | |
| R/W | 14 | 38 | |
| INH | 15 | 39 | |
| DMA | 16 | 36 | |
| EN80 | 17 | 4 | Vai ao UF1 (74LS125) e ao conector J0 |
| KBD | 18 | 35 | Vai ao UE9.13, que habilita o latch do teclado (UH11) |
| ROMEN2 | 19 | 3 | No TK3000 o pino 3 é um **ROMEN único** (ativo em zero quando CD **ou** EF é selecionada). **[I]** equivale ao AND dos pinos 19 e 20 da Apple; UE10 (OU com A13 e /A13) refaz ROMEN1 e ROMEN2 |
| ROMEN1 | 20 | 3 (junto com o 19) | Não existe pino próprio no TK3000; /ROMEN1 é gerado fora (UE10.6 = ROMEN OU A13) |
| MD7 | 21 | 19 | |
| R/W 245 (direção do 74LS245) | 22 | 2 | Liga direto ao DIR do UH10 |
| CASEN | 23 | 30 | |
| CXXXOUT | 24 | 1 | Rede /CXXX, vai aos slots e ao UE4 |
| (sem equivalente) | — | 37 | **Entrada nova.** Rede com R45 (2k2 ao +5 V), D16 (grampo) e C87, ligada à saída /Q do flip-flop UC13A (D = /RESET, clock = A15). Faz um pulso após o reset. **[I]** Parece o "power-on" da MMU, que na Apple é interno |

Ou seja: a MMU do TK3000 faz o mesmo trabalho que a da Apple, com um pino a menos de ROMEN e um pino a mais de entrada, e a lógica externa (UE10, UF9, UF10) cuida de dividir o espaço de ROM em duas metades de 8 KB.

### 5.2 IOU

| Sinal | Apple | TK3000 | Observação |
|---|---:|---:|---|
| GND / +5 V | 1 / 28 | 20 / 40 | |
| LGR/TXT (GR) | 2 | 38 | Rede /GR; alimenta o endereço A12 da ROM de caracteres e a PAL |
| SEGA | 3 | 39 | |
| SEGB | 4 | 31 | |
| SEGC | 5 | — | No TK3000 a rede **/VC** (pino 1) ocupa o lugar de SEGC: vai ao A2 da ROM de caracteres. **[I]** é a mesma linha de contagem vertical com outro nome |
| 80COL (S_80COL) | 6 | 30 | Rede /80VID |
| CASSO | 7 | 22 | |
| SPKR | 8 | 21 | |
| MD7 | 9 | 24 | |
| AN0 | 10 | 29 | |
| AN1 | 11 | 28 | AN1 também vai ao Z80 (UH13) e ao J17 |
| AN2 | 12 | 27 | Jumper X3 |
| AN3 | 13 | 26 | |
| R/W | 14 | 23 | |
| RESET | 15 | 25 | |
| (n.c.) | 16 | — | |
| RA0 | 17 | 7 | |
| RA1 | 18 | 8 | |
| RA2 | 19 | 9 | |
| RA3 | 20 | 10 | |
| RA4 | 21 | 12 | |
| RA5 | 22 | 13 | |
| RA6 | 23 | 14 | |
| RA7 | 24 | 11 | |
| PRAS | 25 | 18 | |
| PHI0 | 26 | 16 | |
| Q3 | 27 | 17 | |
| A6 | 29 | 19 | |
| C0XX | 30 | 15 | Vem do decodificador UE4 do TK3000 (74LS138) |
| IAKD (any key down) | 31 | 35 | Entrada: vem do Z80 (74LS259 UH12, Q1) |
| IKSTRB | 32 | 32 | Entrada: vem do Z80 (UH12, Q0) |
| VID7 | 33 | 36 | |
| VID6 | 34 | 37 | |
| RA9 | 35 | 34 | |
| RA10 | 36 | 33 | |
| CLRGAT | 37 | 5 | |
| WNDW | 38 | 3 | Também lido pelo Z80 (UH13) |
| SYNC | 39 | 4 | |
| H0 | 40 | 6 | |
| (sem equivalente) | — | 2 | **Entrada nova**, ligada à saída de uma porta AND (UF11.8) que combina o RC de reset (R36/C111/D17) com um OU de PHI0 e do bit Q6 do 74LS259. **[I]** habilita ou segura o IOU: o Z80 poderia congelar o IOU. **[?]** a função exata só se confirma com o chip ou com o código do Z80 |

**Consequências práticas.**

- Os adaptadores MMU/IOU em CPLD do projeto "MMU e IOU em CPLD" não encaixam no TK3000 sem refazer a pinagem. Como as funções são quase as mesmas, a lógica "frozen-signal" serviria de base: bastaria redistribuir os pinos e tratar as diferenças (um ROMEN em vez de dois, pino 37 de power-on, pino 2 do IOU). Esse estudo foi feito: veja a pasta `Adaptadoras_TK3000` (esquema KiCad e placa não roteada das adaptadoras MMU e IOU, com a tabela completa de pinos no `LEIA-ME_v1.01.pdf`). O comportamento do pino 37 (MMU) e do pino 2 (IOU) continua **[?]**: nas adaptadoras eles ficam sem ligação.
- O IOU do TK3000 recebe **IKSTRB e IAKD do Z80**, não de um codificador AY-5-3600 no teclado. É por isso que o teclado do TK3000 se comporta, para o 6502, exatamente como o do IIe.


## 6. O subsistema do Z80 (teclado inteligente)

### 6.1 Visão geral

O Z80 (UE15) não está no barramento do 6502. Ele tem um mundo próprio, com ROM, RAM e dois latches, e só conversa com o resto da máquina por **três caminhos**:

| Direção | Caminho | Detalhe |
|---|---|---|
| Z80 → 6502 (tecla) | Latch 74LS374 (UH11) → MD0–MD6 | O 6502 lê $C000; a MMU ativa /KBD, que habilita as saídas do UH11. O bit 7 (strobe) vem do IOU |
| Z80 → IOU | Latch endereçável 74LS259 (UH12) | Q0 = /KSTRB e Q1 = /AKD, ligados às entradas IKSTRB e IAKD do IOU |
| 6502 → Z80 (acesso a $C010) | Interrupção INT do Z80 (UC13B) | Um acesso a $C010 gera INT |
| 6502 → Z80 (dados) | Linha AN1 do IOU lida pelo 74LS365 (UH13) | **[I]** é o único canal de dados visível. Ver 6.5 |

```
 Z80 (UE15)                                  6502 / IOU / MMU
 A0-A6 --------> 74LS374 (UH11) ---Q0-Q6--> MD0-MD6  (lido em $C000)
 A8 (dado), A9-A11 (endereço) -> 74LS259 (UH12)
          Q0 /KSTRB ---------------------------> IOU pino 32
          Q1 /AKD   ---------------------------> IOU pino 35
          Q2 /ACENTO  Q3 /MODE  Q4 /PROG  Q5 /CAPLOCK  --> LEDs no J17 (via 220 ohm)
          Q6 -> D30 -> UF11.10 -> IOU pino 2
          Q7 -> jumper X27 -> /OAPL (botão Open Apple)
 INT <- UC13B <- acesso a $C010 (UE6 /C01X + A0..A3)
 365 (UH13) <- J17_15, SHIFT, J17_13, AN1, ENVID, WNDW  --> D0..D5
```

### 6.2 Mapa de memória e de E/S do Z80 **[V]**

| Faixa | Dispositivo | Como é decodificado |
|---|---|---|
| 0000–1FFF | ROM (UE13, 27C128) | /CE = A13 OU /MREQ (UE9). **O pino A13 da 27C128 está no +5 V**: só a metade alta do chip é usada. O arquivo `tk3000.e13` (8 KB) corresponde a essa metade |
| 2000–3FFF | RAM (UF12, 2 × 2114 = 1 KB) | /CS = /(A13 e MREQ). Só A0–A9 chegam à RAM, então o 1 KB se espelha 8 vezes |
| E/S | 74LS365, 74LS374, 74LS259, matriz | Ver abaixo |

O Z80 trabalha com A14 desligado (pino sem ligação), NMI/WAIT/BUSRQ no +5 V e HALT/BUSAK/RFSH sem uso. O clock vem do 74S109 (UH1): é o complemento de 3,58 MHz (14,30244 / 4 = 3,575611 MHz). **[V]**

### 6.3 O truque do barramento de endereços **[V]**

A instrução `OUT (C),A` do Z80 põe o registrador **B nos fios A8–A15** e **C nos fios A0–A7**. A placa aproveita isso:

- **Escrita de tecla.** Qualquer ciclo de E/S de escrita (IORQ e WR baixos, pela porta OR UE9.8) dá um pulso de clock no UH11 e no UH12. O UH11 captura **A0–A6 como dado**, ou seja, o valor de C: o código ASCII da tecla sai em C. A saída de dados do Z80 (D0–D7) não é usada para isso.
- **Latch endereçável.** No UH12 (74LS259), o dado é o fio **A8** (bit 0 de B) e o endereço do bit é **A9–A11** (bits 1–3 de B). Assim `LD B,0x82 : OUT (C),A` zera o bit 1 do latch, isto é, **/AKD**, e `LD B,0x83` o seta de novo. Os valores 0x82 e 0x84 aparecem no código da ROM (endereços 0362 e 03C1), o que confirma o uso. Como A15 fica em 1 nesses acessos, o 74LS365 permanece desligado.
- **Varredura da matriz.** O teclado tem 12 linhas Y (Y0–Y11) e 8 colunas X (X0–X7). As linhas Y são os fios A0–A11, cada um por um diodo 1N914 (D4–D15, com o catodo no teclado): quando o Z80 põe um fio em zero, a linha Y correspondente vai a zero. As colunas X voltam ao barramento de dados por resistores de 1 kΩ (R55–R62) com pull-up de 2k2 (R63–R70); uma tecla apertada puxa a coluna a zero. O Z80 lê com `IN A,(C)` com A15 = 1 (74LS365 desligado), e **o barramento de dados flutuando faz o papel de entrada**.
- **Entradas diretas (74LS365, UH13).** Com A15 = 0 e IORQ baixo, o 74LS365 coloca no barramento: D0 = J17.15, D1 = SHIFT (J17.28), D2 = J17.13, D3 = AN1, D4 = ENVID (jumper X1/X2), D5 = WNDW. Os sinais J17.13 e J17.15 não têm nome no esquema (**[?]** provavelmente CTRL e outra tecla especial).

### 6.4 Latch endereçável 74LS259 (UH12) **[V]** quanto às ligações

| Saída | Rede / destino | Função |
|---|---|---|
| Q0 | /KSTRB → IOU pino 32 | Strobe de tecla (IKSTRB) |
| Q1 | /AKD → IOU pino 35 | Any key down (IAKD) |
| Q2 | /ACENTO → J17.32 (220 Ω) | LED do estado "acento pendente" **[I]** |
| Q3 | /MODE → J17.3 (220 Ω), R117 e UE10.9 | LED |Mode| e **seletor do conjunto de caracteres acentuado** (seção 7) |
| Q4 | /PROG → J17.4 (220 Ω); jumper X23 (aberto) liga a /CAPL | LED PROG; opcionalmente força o botão Closed Apple |
| Q5 | /CAPLOCK → J17.31 (220 Ω) | LED Caps Lock |
| Q6 | D30 → OU com PHI0 → UF11.10 → IOU pino 2 | **[?]** controle do IOU |
| Q7 | Jumper X27 (aberto) → /OAPL | Força o botão Open Apple |

A limpeza do latch (/CLR) vem do circuito RC de reset (R36, C111, D17), então tudo começa zerado.

### 6.5 Handshake com o 6502

- **Z80 → 6502.** Para entregar uma tecla, o Z80 coloca o código no UH11 (7 bits em MD0–MD6), baixa /AKD e /KSTRB. O IOU coloca o bit 7 do $C000 em 1; o 6502 lê $C000 e depois $C010 para limpar o strobe. **[I]** (fluxo idêntico ao do IIe; as ligações acima são **[V]**).
- **6502 → Z80: INT.** Os diodos D19–D23 (anodos em A0–A3 e em /C01X) formam um OU com pull-down (R112) que alimenta o flip-flop UC13B. O resultado é zero **apenas quando o endereço é $C010** (A0–A3 = 0 com /C01X ativo). O flip-flop faz o INT cair no próximo PHI1, e é rearmado pelo reconhecimento de interrupção do Z80 (M1 e IORQ, por D26/D27). **[V]** na lógica; **[I]** na interpretação "o 6502 avisa o Z80 de que consumiu a tecla".
- **6502 → Z80: dados (macros do disco).** O único dado que o Z80 consegue ler do lado do 6502 é a linha **AN1** (anunciador 1, $C05A/$C05B), via UH13, mais o próprio INT. **[I]** Portanto o carregamento de macros do disco para o Z80 deve usar um protocolo serial em AN1, com $C010 como sinal de passo, e tudo o que for mais rápido que isso não passa. **[?]** O protocolo exato não foi decodificado.

### 6.6 O firmware (`tk3000.e13`, 8 KB) **[V]** quanto ao que foi lido

| Endereço | Conteúdo |
|---|---|
| 0000 | `RST 38h`. O reset do Z80 cai no mesmo vetor da interrupção |
| 0038 | Tratador comum. Testa o bit 3 de (200Eh) para separar "primeiro reset" de "interrupção" e salta para 07AEh |
| 0043 | Rotina de inicialização da RAM: copia 16 bytes de 0056h para 2100h e grava o flag 6Ch em 200Eh, depois salta para 0800h. É chamada (0291) quando a RAM não tem a assinatura **A5h 5Ah** em 2000h/2001h |
| 00C9–00E3 | Autoteste da RAM do Z80 (padrões AAh e 55h sobre 2000h em diante); em caso de erro, IYL = 10h |
| 0066 | Vetor NMI: `RETN` (a NMI está no +5 V) |
| 0080 e 1400 | Texto de copyright "*1985 COPYRIGHT** MICRODIGITAL ELETRONICA" e uma cópia invertida e embaralhada ("**HPUORR MLIULIAZG RAERST*"); parece assinatura, sem função de teclado **[?]** |
| 0200–021F | Quatro grupos de 8 bytes de códigos ASCII (`@ ` { ~ \|`, `_ e i o u`, `[ e i # u`, `\ & i } u`). Coincidem com as posições que mudam de glifo no modo acentuado da ROM de caracteres (seção 7). **[I]** tabela de apoio à composição de acentos |
| 0220–02FF | Código: inicialização, autoteste, `IM 1`/`EI`, tratamento de teclas |
| 02B9 | `IM 1` e `EI` (modo de interrupção 1) |
| 1500–17FF | Tabela das palavras-chave do Applesoft/ProDOS com os nomes **escritos de trás para a frente** (DELETE, CATALOG, STORE, DATA, READ, NORMAL, RIGHT$, LEFT$, HLIN, STOP, CALL, PEEK, POKE, PLOT, ...). É a base da **expansão de palavra-chave por tecla** **[I]** |
| 1C00–1FFF | **Oito tabelas de teclas** de 128 bytes cada (abaixo) |
| 0D80, 0F80, 1081, 1280, 1444, 1600, 1800 | Áreas livres (FFh) — cerca de 2,4 KB mais 1 KB final |

**Tabelas de teclas (1C00–1FFF).** Cada tabela tem 16 linhas de 8 bytes e é indexada por (grupo Y, coluna X): as linhas pares têm X0–X7 e as ímpares têm as duas colunas extras (X8, X9) mais 6 bytes de enchimento (41h = 'A' ou 7Fh). Primeira tabela (QWERTY normal, 1C00):

| Linha (offset) | X0–X7 |
|---|---|
| 1C00 | ESC 1 2 3 4 6 5 7 |
| 1C10 | TAB q w e r y t u |
| 1C20 | a d s h f g j k |
| 1C30 | z x c v b n m , |
| 1C40 | / BS 0 1 2 3 \ = |
| 1C50 | ) ESC 4 5 6 7 ` p |
| 1C60 | * → 8 9 . + CR VT |
| 1C70 | ? ESPAÇO ( - CR , DEL LF |

(Note o "6 5", "y t", "d s", "h f g": a ordem dentro da linha segue a fiação física da matriz, não a ordem do alfabeto.)

| Tabela | Offset | Conteúdo |
|---|---|---|
| 1 | 1C00 | QWERTY, sem Shift |
| 2 | 1C80 | QWERTY, com Shift |
| 3 | 1D00 | **Dvorak**, sem Shift |
| 4 | 1D80 | Dvorak, com Shift |
| 5 | 1E00 | QWERTY com Control (códigos de controle: 11h = Ctrl-Q, 17h = Ctrl-W etc.) **[V]** |
| 6 | 1E80 | **[I]** QWERTY com Control e Shift |
| 7 | 1F00 | **[I]** Dvorak com Control |
| 8 | 1F80 | **[I]** Dvorak com Control e Shift |

O modo **acentuado** (|Mode|, LED /MODE) não está em tabela própria nesta ROM: é um estado do Z80 que, com o código de tecla, compõe vogal + acento. O hardware de apoio está na seção 7. As rotinas de composição (acentos "~", "´", "^", "`", cedilha) não foram decodificadas nesta versão. **[?]**


## 7. Vídeo, clocks e ROM de caracteres

### 7.1 Clocks **[V]**

- Cristal **14,30244 MHz** (Y1). A Apple usa 14,31818 MHz (NTSC). 14,30244 = 4 × 3,575611 MHz, a subportadora de cor do PAL-M.
- O 74S109 UH1 divide por 2 e por 4 e produz as redes /7M e /3,58M, que alimentam o PAL UG1, o conector J0 e o Z80 (complemento de 3,58 MHz).
- O oscilador é um BF494 (Q4) com o cristal Y1, bufferizado pelo UF1 (74LS125). O jumper X25 leva o /14M ao slot 7 (J7.24); o diodo D31 e o R119 aplicam o /14M ao pino 13 (/CLR) do UE11B. **[V]**

### 7.2 Temporizador PAL16R8 (UG1) **[V]**

A pinagem do UG1 é a do **PAL 341-0170A da Apple (TMG, DRAM Video Timing Generator)**: 14M, 7M, CREF (3,58M), H0, VID7, SEGB, GR', CASEN', 80COL', ENTMG', LDPS', VID7M, PHI1, PHI0, Q3', CAS', RAS'. Todas as redes batem com o repositório "PAL_G1". Com isso o TK3000 provavelmente usa a **mesma PAL (mesmas equações)** da Apple, com duas diferenças de ligação:

1. O pino 7 (GR') passa por uma porta AND (UF11.11) que combina /GR com **/FRCTXT** ("force text"), uma entrada vinda do conector J0 (placa de 80 colunas). **[V]**
2. O pino 5 (VID7) pode receber o /VID7 direto ou o /VID7 passado por um XOR (UF9.8) com o flip-flop de linha UE11A, conforme o jumper X21/X22. **[V]**

### 7.3 Inversão de fase da cor a cada linha (PAL-M) **[I]**

O flip-flop UE11A (74LS74) tem D = /Q e é clocado por /CLRGAT, que o IOU gera uma vez por linha de vídeo: ele troca de estado **a cada linha**. A saída alimenta (UF9.5, UF9.9, UF10.5, UE11.5):

- XOR com o /7M (UF9.4, UF9.6) → clock do UE11B, que gera a referência de cor com **fase invertida linha a linha**, como exige o PAL (alternância de V);
- XOR com /VID7 (UF9.8), o bit de atraso de meio ciclo de cor de uma célula de pixel, pelo jumper X21;
- NAND com /GR (UF10.5/6), que entra no endereço A11 da ROM de caracteres (seção 7.4).

O diagrama de blocos da Microdigital fala em "TK 3000 COLOR" e mostra o modulador de canal 2; no redesenho o modulador foi retirado e a saída é composta, tomada em J12/J13 depois do estágio Q2/Q3 (BC558 + BC548 como seguidor de emissor). **[V]** no esquema; a função de fase por linha é **[I]** (coerente com PAL-M, mas não medida).

### 7.4 ROM de caracteres (UF7, 27C64) **[V]** ligações

| Pino do UF7 | Rede | Origem |
|---|---|---|
| A0 | SEGA | IOU pino 39 |
| A1 | SEGB | IOU pino 31 |
| A2 | VC | IOU pino 1 |
| A3–A8 | VID0–VID5 | UH9 (74LS374), cópia latcheada do dado de vídeo (MD0–MD5) |
| A9 | /RA9 | IOU pino 34 |
| A10 | /RA10 | IOU pino 33 |
| **A11** | **UF11.3** | **AND(UF10.6, UE10.8)**, explicada abaixo |
| A12 | /GR | IOU pino 38 |
| /OE (20) | /ENVID | J19, X2 |
| 22 | /WNDW | IOU pino 3 |

A Apple liga RA9/RA10 e GR ao endereço da ROM de vídeo; o TK3000 faz o mesmo e **acrescenta A11**, que vale (em termos lógicos):

```
A11 = NAND(GR, UE11A.Q)  AND  OR(MODE, GR)
         |-- UF10.6 --|        |-- UE10.8 --|
```

- Em **modo gráfico** (GR ativo), A11 = /UE11A.Q: alterna a cada linha de vídeo, junto com a fase da cor. **[I]** A ROM tem quatro conjuntos de 2 KB; os conjuntos 2 e 3 são padrões de pontos/barras (gráficos de baixa resolução), sendo o 3 igual ao conjunto 1 da Apple e o 2 uma variante. A alternância por linha seria a versão em ROM da inversão de fase PAL.
- Em **modo texto** (GR inativo), A11 = **MODE**, o bit Q3 do 74LS259, que é o estado da tecla |Mode|. Com |Mode| ativo, a ROM entrega o conjunto acentuado; sem ele, o conjunto normal. **[I]**

O resultado, conferido nos dumps: o conjunto 1 (alternativo) tem 24 dos 32 glifos de MouseText idênticos aos da Apple e 8 redesenhados ($40, $41, $43, $44, $46, $47, $4F, $50). O conjunto 0 (modo acentuado) muda $23, $26, $5B–$5D, $5F, $60, $7B–$7E (e as cópias em vídeo normal). Ver o relatório de comparação de ROMs (v1.01).

> **Polaridade.** O nome /GR do KiCad não diz se a rede é alta ou baixa em modo texto. As conclusões acima sobre "texto" e "gráfico" supõem a polaridade da Apple (LGR/TXT alto em gráfico). Um teste na placa (POKE do relatório de comparação) confirma.

## 8. Slots, conector auxiliar e periféricos

- **Slots J1–J7**: 50 vias cada. Cada um recebe /IOSELn (74LS138 UE4: A8–A11, CXXX e PHI1) e /DEVn (74LS138 UE5: A4–A7, C0XX). O UE6 (74LS138) gera /C06X (leitura dos botões e saídas dos temporizadores pelo 74LS251 UE7), /C07X (disparo dos temporizadores do NE558 UE8), /STB e /C01X (este último é usado como disparo de interrupção do Z80).
- **Slot 1, pino 35: /ENKBD.** No slot 1 o pino 35 é o /ENKBD, ligado ao UE9.12. Ele entra no OU que habilita as saídas do latch de teclado (UH11): uma placa no slot 1 pode desabilitar o teclado do Z80. **[V]** a ligação; **[I]** a intenção (teclado alternativo).
- **J0, 60 vias (conector auxiliar)**: 3,58M, VID7M, SYNC, PRAS, VC, C07X, WNDW, SEGA/SEGB, RA0–RA7 e RA9/RA10, MD0–MD7, VID0–VID7, ROMEN1/ROMEN2, EN80, R/W80, ALTVID, SEROUT, ENVID, LDPS, PCAS, CASEN, FRCTXT, PHI0, PHI1, /14M, /7M, /Q3, H0, ENTMG. O repositório confirma que a placa de 80 colunas é opcional e vai neste conector.
- **J8, DE-9**: joystick/paddles no lugar do soquete de 16 pinos da Apple. PDL0–PDL3, botões /OAPL, /CAPL, /SW2 (via 74LS251) e +5 V. Os mesmos sinais saem no J15 (16 vias) e os botões Open/Closed Apple do Z80 (X23/X27) podem ser forçados por jumper.
- **Cassete.** J9 (EAR/MIC) e J10 (EAR); o jumper X6 escolhe entrada independente (README do repositório).
- **Alimentação.** J14 (7 vias): +5 V (2 pinos), GND, −5 V, +12 V, −12 V, todos fornecidos pela fonte externa; L1–L3 só filtram.

## 9. Quadro de diferenças em relação ao Apple IIe Enhanced

| Item | Apple IIe Enhanced | TK3000 //e |
|---|---|---|
| Teclado | Teclado separado com codificador AY-5-3600 (e ROM 342-0132-C) e matriz de 8 × 10 | **Z80A** com firmware próprio (tabelas QWERTY/Dvorak/Control, acentos, macros, LEDs), matriz de 12 × 8 + extras |
| MMU / IOU | Chips da Apple, GND no pino 1 | Chips próprios, GND no 20 e +5 V no 40; um ROMEN, VC no lugar de SEGC, entradas novas (MMU 37, IOU 2) |
| ROM | Duas ROMs de 8 KB (CD e EF) | Uma ROM de 16 KB (UF4, dump `tk3000.f4f6`); ROMEN único na MMU, dividido em ROMEN1/ROMEN2 por lógica externa |
| Vídeo | NTSC, 14,31818 MHz | PAL-M, 14,30244 MHz, inversão de fase por linha, saída composta |
| ROM de caracteres | 4 KB (dois conjuntos de 2 KB) | 8 KB (quatro conjuntos de 2 KB): normal, MouseText, acentuado, padrões de gráfico |
| Temporizador | PAL 341-0170A | Mesma pinagem; entradas GR' e VID7 passam por lógica nova (FRCTXT, XOR por linha) |
| Mensagens | Inglês | Português (Applesoft, autoteste, teclado) |
| Joystick | Soquete de 16 pinos | DE-9 |
| 80 colunas | Slot auxiliar (placa de 1 KB + 64 KB) | Conector J0 de 60 vias, opcional; **o modelo base não tem 80 colunas** |

## 10. A ideia do adaptador USB para o TK3000

O adaptador USB do Apple IIe (projeto AdKbd IIe, Raspberry Pi Pico no conector do teclado) pode ser adaptado ao TK3000, e o esquema mostra três caminhos, do mais simples ao mais ousado:

1. **Pico no lugar do teclado (J17) — recomendado.** O Z80 continua fazendo a varredura. O Pico emula a **matriz**: lê as linhas Y0–Y11 (zero quando o Z80 as baixa por diodo) e responde nas colunas X0–X7 (dreno aberto, puxando a zero quando a tecla USB correspondente está apertada), mais SHIFT, os dois sinais J17.13/J17.15 e /RESET. Os LEDs (/MODE, /ACENTO, /PROG, /CAPLOCK) saem do J17 por 220 Ω e o Pico pode lê-los. **Vantagem:** mantém os acentos, o Dvorak, a expansão de palavras-chave e as macros do firmware original. **Cuidados:** os níveis de repouso das linhas Y e a tolerância de 5 V do RP2040 (o mesmo que se resolveu no AdKbd IIe, com diodos Schottky nas colunas e fio direto nas linhas); o 1 kΩ + 2k2 forma um divisor, e o Pico precisa levar a coluna a zero com folga.
2. **Pico no lugar do Z80 (UE15), com a mesma interface de latches.** Substitui o firmware: o Pico emularia o 74LS374/74LS259 (código de tecla, /KSTRB, /AKD, LEDs) e leria a INT (acesso a $C010). Permite um teclado USB completo sem a matriz, mas perde (ou obriga a reescrever) os recursos do firmware original.
3. **Cartão no slot 1 com /ENKBD.** O pino 35 do slot 1 desabilita o latch do teclado; um cartão poderia injetar teclas por outro caminho. Depende de confirmar se o cartão consegue responder em $C000, o que o barramento do TK3000 permite em princípio mas não foi verificado. **[?]**

O caminho 1 reaproveita quase tudo do AdKbd IIe: troca a tabela de teclas USB → (X, Y) pela da matriz do TK3000 (a tabela da seção 6.6 serve de guia) e acrescenta a leitura dos LEDs.

## 11. O que ficou em aberto

1. **Função exata do pino 2 do IOU e do pino 37 da MMU.** Só um teste na placa (osciloscópio) ou o código do Z80 resolve.
2. **Protocolo 6502 → Z80** para carregar macros: parece usar AN1 e o INT de $C010; falta decodificar as rotinas do Z80 (a ROM tem várias chamadas por `RST 08h/28h/30h` e saltos calculados, que a desmontagem recursiva não segue).
3. **Composição de acentos e tabelas do modo |Mode|** (rotinas do Z80 e o uso da tabela de 0200–021F).
4. **Função do `sc01a.bin`** (PROM bipolar de 512 bytes, linhas de 4 bytes). Não há CI correspondente na placa redesenhada; pode ser o conteúdo do PAL ou uma PROM de teste. **[?]**
5. **Polaridade e uso do A11 da ROM de caracteres** em modo gráfico, a confirmar na placa.
6. **Diferença de 186 bytes entre `341-0028-a.rom` e o "DISK II P6A" da Árvore:** outro dump ou revisão, não analisada.
7. O esquema redesenhado pode conter erros; valeria conferir os pontos críticos (UH12, UH13, UC13, UE9) com o original da Microdigital (`Esquema-TK3000.rar` na Árvore).

## 12. Arquivos e ferramentas

- `TK3000_Z80_e13_listagem_v1.01.lst`: desmontagem recursiva da ROM do Z80.
- Ferramentas novas (em `Documents/Claude/Ferramentas`): `bin/z80rec.py` (desmontador Z80 recursivo) e a biblioteca `z80dis` em `pylib/`.
- Relatório de comparação de ROMs: `Comparacao_ROM_TK3000_vs_IIe_Enhanced_v1.01`.
- Adaptadoras MMU/IOU (esquema e placa, sem rotear): `Adaptadoras_TK3000/`.

## Fontes

- Repositório "TK3000" (Clemar Folly Jr.): `KiCad/TK3000/TK3000.kicad_pcb`, `Apoio/TK3000_DiagramaBlocos_final.svg`, `PAL_G1/`, README.
- ROMs do TK3000 (`tk3000.e13`, `tk3000.f4f6`, `tk3000.f7`, `sc01a.bin`).
- Projeto "MMU e IOU em CPLD" (tabelas de pinagem da MMU e do IOU da Apple).
- Wikipedia, "TK-3000 IIe"; código-fonte do AppleWin (`Keyboard.cpp`), que cita o emulador de TK3000 de Fábio Belavenuto.
