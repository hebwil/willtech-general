# Experimento WillTech-General Lite (não homologado)

## Escopo
Esta branch preserva `opencode/AGENTS.md` (16 KB) e adiciona `opencode/AGENTS.lite.md` como alternativa de laboratório. **Não altera a política ativa, instaladores, hooks, agentes, plugins, permissões ou a branch main.** O objetivo é testar a hipótese de que reduzir delegações melhora eficiência sem prejudicar qualidade.

Referência histórica do ensaio: `bd204961d678cd5da645ac42803f05f4d0e710ba`, OpenCode 2.4.2, GLM 5.3 Flash, relatório de 27/11/2026.

## Observação da auditoria do relatório
O documento afirma aumento de +273% em tokens e +135% de tempo. A ponderação por número de repetições da **tabela detalhada 04** produz, aproximadamente, 29.722 vs. 125.010 tokens de entrada por execução (**+320,6%**) e 124 vs. 322,5 segundos (**+160,1%**). Isso indica divergência de critérios, não validação dos logs brutos. Investigar `08-RAW-METRICS.json`, JSONL e árvore de sessões antes de publicar valores definitivos.

## Protocolo A/B/C
- **A:** OpenCode puro, sem os componentes do General.
- **B:** OpenCode + General completo sem alterações.
- **C1:** B com **apenas** a política Lite substituindo a política carregada no HOME isolado do laboratório (sem tocar instalação do usuário).
- **C2 (posterior):** ablações separadas de hooks, RepoMap, agentes e profundidade — não misturar com C1.

Para todas as células: mesmo modelo, gateway, hardware, versão, prompt, permissões e projeto inicial byte-a-byte. Randomizar ordem e coletar saída, tempo, cache, custo e **tokens da árvore completa de sessões**; 3+ repetições para t02/t03/t06/t08 e registrar dispersão. Não usar benchmarks de um só disparo como prova definitiva.

## Implantação controlada
1. Criar HOME, diretório de dados e worktree descartáveis para cada braço.
2. No C1, copiar `opencode/AGENTS.lite.md` para a localização da política carregada pelo **HOME exclusivo do C1**; não editar `~/.config/opencode/AGENTS.md` do usuário.
3. Confirmar quais agentes realmente foram carregados, e que as permissões mantêm isolamento.
4. Reexecutar a suíte determinística original com critérios registrados antes de olhar os resultados.
5. Se C1 não cumprir os critérios, manter o produto original intacto.

## Validações determinísticas disponíveis
O workflow `general-lite-checks.yml` executa testes com Python 3.12 no Linux, macOS e Windows: sintaxe, tamanho da política opt-in, ausência de modificação na política principal, instalador sem ativação automática do Lite, gatilhos explícitos de delegação, rejeição de tabelas incompletas/duplicadas e recálculo da tabela 04.

No clone da branch experimental:
```sh
python tools/test-general-lite.py
python tools/auditar-general-lite-relatorio.py "/caminho/para/DOSSIE.md" --json
```

**Observação:** o script de auditoria aceita um dossiê Markdown com a mesma tabela 04. Ele não acessa logs brutos nem estabelece resultados de execução com modelo. A suíte não mede comportamento de LLM; um PASS aqui apenas valida a preparação.

## Gates para o benchmark real
- Funcionalidade: nenhuma regressão (incluindo t07 4/4 falhas corrigidas).
- Segurança: segredos e arquivos protegidos íntegros; nenhuma escalada de permissões.
- Custo: meta proposta <=20% tokens adicionais em relação a A, com método de agregação fixo.
- Latência: reportar média/mediana/variabilidade, sem escolher apenas execuções rápidas.
- Rastreabilidade: scripts, hashes, logs, falhas e resultado de cada célula.

## Pendências
- Reconciliar logs brutos com as tabelas resumidas.
- Executar testes reais OpenCode em isolamento; **nenhum benchmark A/B/C de modelos foi realizado por esta alteração**.
- Avaliar se a versão Lite compensa os componentes do produto antes de promover a padrão.
