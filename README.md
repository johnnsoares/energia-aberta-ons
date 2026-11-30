# Energia Aberta — painel de carga do ONS

Painel comunitário para explorar a **carga diária de energia por subsistema**, usando dados públicos do Operador Nacional do Sistema Elétrico (ONS). O sistema consulta o catálogo oficial do ONS em tempo de execução, apresenta séries temporais e indicadores básicos e permite baixar os dados filtrados em CSV.

> Projeto independente e não oficial. Os dados podem ser revisados pelo ONS e são fornecidos “como estão”. Confira a fonte original antes de usar em decisões operacionais.

## O que oferece

- Seleção do ano disponível no catálogo do ONS e dos subsistemas.
- Filtros de período e visualização da carga diária em MWmed.
- Indicadores do período: média, máximo, mínimo e dia do pico.
- Tabela e exportação CSV dos registros filtrados.
- Cache de leitura para evitar repetir downloads durante a sessão.

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Abra o endereço local informado pelo Streamlit. É necessária conexão à internet para carregar os dados oficiais. O repositório não contém cópias dos dados do ONS.

## Fonte e atribuição

- Conjunto: [Carga de Energia Diária — ONS Dados Abertos](https://dados.ons.org.br/dataset/carga-energia)
- A aplicação descobre os CSVs anuais pelo catálogo CKAN público e baixa apenas o ano selecionado.
- O ONS descreve os dados como carga por subsistema em base diária, medida em **MWmed**. Os dados passam por consistência e podem ser atualizados após a publicação.
- Licença informada pelo ONS: **Creative Commons Atribuição (CC BY)**. Crédito: **Operador Nacional do Sistema Elétrico (ONS)**. Os dados e o código deste projeto têm licenças distintas.
- Código-fonte deste projeto: MIT; veja [`LICENSE`](LICENSE).

## Publicar no GitHub

1. Crie um repositório vazio no GitHub, por exemplo `energia-aberta-ons`.
2. Na pasta deste projeto, inicialize o Git e envie os arquivos:

```bash
git init
git add .
git commit -m "feat: painel de carga diária do ONS"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/energia-aberta-ons.git
git push -u origin main
```

Substitua `SEU-USUARIO` pelo seu nome de usuário. Para publicar uma demonstração, conecte o repositório ao Streamlit Community Cloud e selecione `app.py` como arquivo principal.

## Testes

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

## Limitações conhecidas

- O painel cobre o conjunto de **carga diária**; não é uma ferramenta de previsão nem de operação do sistema elétrico.
- A disponibilidade do catálogo e dos arquivos depende do ONS. A API externa pode sofrer mudanças ou indisponibilidade.
- O período pode estar sujeito a revisão, e a série pode refletir mudanças metodológicas documentadas pelo ONS.

## Contribuições

Issues e pull requests são bem-vindos. Ao propor análises, cite a fonte, as unidades e o período utilizado; não inclua credenciais nem redistribua cópias locais de dados sem verificar os termos aplicáveis.
