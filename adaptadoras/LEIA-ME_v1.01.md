# Adaptadoras MMU e IOU: TK3000 //e → chips do Apple IIe (v1.01)

**Tabajara Labs** — 20/12/2026 — **NÃO TESTADO em placa. Placa posicionada, mas NÃO roteada.**

## O que é

Duas placas adaptadoras, uma para a MMU (UH4) e outra para a IOU (UH6) do TK3000 //e (Microdigital). Cada uma tem um **plugue DIP‑40** que entra no soquete do chip do TK3000 e um **soquete DIP‑40** que recebe a MMU ou a IOU do Apple IIe (ou os seus adaptadores CPLD). As trilhas fazem a troca de pinos, porque os chips do TK3000 (MC168300 e MC168310) têm pinagem própria: GND no pino 20 e +5 V no pino 40, contra GND no 1 e +5 V no 25 (MMU) ou 28 (IOU) da Apple.

A correspondência vem da netlist do esquema redesenhado do TK3000 e das tabelas de pinos da MMU/IOU do Apple IIe (projeto "MMU e IOU em CPLD"). Detalhes da análise em `Analise_Hardware_TK3000_v1.01.pdf`.

## Estado

| Item | Estado |
|---|---|
| Esquema (KiCad 10) | feito; ERC sem erros (só avisos de biblioteca/grade) |
| Placa | footprints posicionados, contorno, serigrafia; **sem trilhas** |
| DRC | 0 violações; itens "não conectados" = trilhas por rotear |
| Netlist | conferida por script contra a tabela de pinos (todos os pinos batem) |
| Teste em hardware | **nenhum** |

## Layout da placa

Plugue à esquerda, soquete Apple à direita, 29,76 mm livres entre eles para as trilhas. Pino 1 no canto superior esquerdo dos dois. A placa não fica sobre o chip: ela "pendura" ao lado, então confira a folga com os componentes vizinhos do TK3000 antes de mandar fabricar. Uma versão empilhada (plugue embaixo, soquete em cima, em duas camadas de placa) é possível, mas não foi feita.

## MMU: TK3000 → Apple IIe

| Pino TK3000 | Sinal | Pino(s) Apple IIe |
|---:|---|---|
| 1 | CXXX | 24 |
| 2 | RW245 | 22 |
| 3 | ROMEN | 19 e 20, via AND (U1 74HC08) |
| 4 | EN80 | 17 |
| 5 | PHI0 | 3 |
| 6 | PRAS | 5 |
| 7 | Q3 | 4 |
| 8 | RA7 | 13 |
| 9 | RA6 | 12 |
| 10 | RA5 | 11 |
| 11 | RA0 | 6 |
| 12 | RA4 | 10 |
| 13 | RA3 | 9 |
| 14 | RA2 | 8 |
| 15 | RA1 | 7 |
| 16 | A2 | 39 |
| 17 | A1 | 40 |
| 18 | A0 | 2 |
| 19 | MD7 | 21 |
| 20 | **GND** | **1** |
| 21 | A3 | 38 |
| 22 | A4 | 37 |
| 23 | A5 | 36 |
| 24 | A6 | 35 |
| 25 | A7 | 34 |
| 26 | A8 | 33 |
| 27 | A9 | 32 |
| 28 | A10 | 31 |
| 29 | A11 | 30 |
| 30 | CASEN | 23 |
| 31 | A12 | 29 |
| 32 | A13 | 28 |
| 33 | A14 | 27 |
| 34 | A15 | 26 |
| 35 | KBD | 18 |
| 36 | DMA | 16 |
| 37 | PWRON (entrada extra do TK3000) | sem ligação |
| 38 | RW | 14 |
| 39 | INH | 15 |
| 40 | **+5 V** | **25** |

**ROMEN.** A MMU do TK3000 tem uma única saída ROMEN (pino 3); a lógica da placa (UE10/UF9) a divide em /ROMEN1 e /ROMEN2 pelo A13. A MMU da Apple tem duas saídas (pinos 19 e 20). O U1 (74HC08, uma porta usada) faz o AND das duas e entrega no pino 3. As entradas e saídas livres do U1 estão aterradas/abertas.

## IOU: TK3000 → Apple IIe

| Pino TK3000 | Sinal | Pino(s) Apple IIe |
|---:|---|---|
| 1 | VC | 5 |
| 2 | EXTRA (entrada extra do TK3000) | sem ligação |
| 3 | WNDW | 38 |
| 4 | SYNC | 39 |
| 5 | CLRGAT | 37 |
| 6 | H0 | 40 |
| 7 | RA0 | 17 |
| 8 | RA1 | 18 |
| 9 | RA2 | 19 |
| 10 | RA3 | 20 |
| 11 | RA7 | 24 |
| 12 | RA4 | 21 |
| 13 | RA5 | 22 |
| 14 | RA6 | 23 |
| 15 | C0XX | 30 |
| 16 | PHI0 | 26 |
| 17 | Q3 | 27 |
| 18 | PRAS | 25 |
| 19 | A6 | 29 |
| 20 | **GND** | **1** |
| 21 | SPKR | 8 |
| 22 | CASSO | 7 |
| 23 | RW | 14 |
| 24 | MD7 | 9 |
| 25 | RESET | 15 |
| 26 | AN3 | 13 |
| 27 | AN2 | 12 |
| 28 | AN1 | 11 |
| 29 | AN0 | 10 |
| 30 | 80VID | 6 |
| 31 | SEGB | 4 |
| 32 | KSTRB | 32 |
| 33 | RA10 | 36 |
| 34 | RA9 | 35 |
| 35 | AKD | 31 |
| 36 | VID7 | 33 |
| 37 | VID6 | 34 |
| 38 | GR | 2 |
| 39 | SEGA | 3 |
| 40 | **+5 V** | **28** |

O pino 16 do chip da Apple fica sem ligação. O pino 2 do chip da Apple (LGR/TXT, **saída**) vai ao pino 38 (GR) do TK3000. O pino 2 do TK3000 é uma **entrada** extra, alimentada por um AND com o circuito RC de reset; não se liga ao pino 2 da Apple (seriam duas saídas em contenção).

## Ressalvas (leia antes de usar)

1. **Nada foi testado em placa.** A correspondência é inferida do esquema; qualquer divergência entre o esquema redesenhado e a placa real aparece aqui.
2. **SEGC = VC** (pino 1 do TK3000 ↔ pino 5 da Apple) é inferência: VC vai ao A2 da ROM de caracteres. Confirmar no esquema do Apple IIe.
3. **Polaridades** de KSTRB, AKD e GR assumidas iguais às da Apple; não foram comparadas lado a lado.
4. **Pino 2 do IOU e pino 37 da MMU do TK3000** (entradas de power‑on/reset externas): deixados sem ligação porque o chip da Apple faz isso por dentro. Se o pino 2 tiver outra função (suspeita de relação com o bit Q6 do Z80), a troca perde esse controle.
5. **Comportamento interno** (chaves de software, modo de caracteres) pode diferir entre os chips; só o teste em placa mostra.
6. As ligações de alimentação são feitas por plano/trilha larga ao rotear; C1 (100 nF) desacopla +5 V/GND no meio da placa.

## Arquivos

- `Adaptador_MMU_TK3000_v1.01/` e `Adaptador_IOU_TK3000_v1.01/`: projeto KiCad 10 (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`) e `saida/` com PDFs, netlist e relatórios ERC/DRC.
- `lib/TK3000_adapt.kicad_sym` e `lib/TK3000_adapt.pretty/`: símbolos e footprints (DIP40_Plug, DIP40_Socket, DIP‑14, capacitor).
- `ferramentas/gerar_adaptadoras_v1.01.py`: gerador dos arquivos KiCad (com `pcb_head.txt` e `modelo.kicad_pro`). Rode `python3 gerar_adaptadoras_v1.01.py <pasta>`.

## Próximos passos

Rotear as duas placas (a mais crítica é a de clock/endereços: PHI0, Q3, PRAS, A0‑A15), gerar Gerbers, montar e testar primeiro com o chip original do TK3000 e depois com o do Apple IIe.
