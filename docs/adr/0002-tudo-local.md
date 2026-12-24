# ADR 0002 — Tudo local

- **Estado:** aceita · **Data:** 2026-10-16

## Contexto

Seria mais rápido mandar currículo e vaga para uma API de modelo grande e pedir a análise. Currículo carrega nome completo, telefone, endereço, histórico de empregadores e salário pretendido — dado pessoal, de uma pessoa que está vulnerável no processo.

## Decisão

Nada sai da máquina. A Fase 1 é determinística e local; a Fase 3 usa modelo local pelo Ollama. Nenhuma dependência que faça requisição para serviço de terceiro, e o teste de arquitetura verifica que não há cliente HTTP no projeto.

## Consequências

- A ferramenta pode ser usada com currículo de outra pessoa sem pedir permissão a ninguém.
- O resultado é reproduzível: mesmo texto, mesmo relatório, sem depender da versão de um modelo remoto.
- Custo: a correspondência por significado exige o Ollama instalado, e fica para a Fase 3.
