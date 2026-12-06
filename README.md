# ⚙️ Wishlist API v2 (`wishlist_api`)

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white)
![Flask / API](https://img.shields.io/badge/Backend-API-green?style=for-the-badge)
![Alembic](https://img.shields.io/badge/Database-Migrations-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Concluído-brightgreen?style=for-the-badge)

Uma API de backend robusta e completa desenvolvida em **Python** (Flask) para o gerenciamento avançado de listas de desejos (wishlists), contando com autenticação de usuários, suporte a múltiplos usuários e listas, controle de migrações de banco de dados e arquitetura modular.

---

## 🎯 Qual problema resolve?
Aplicações modernas de listas de desejos exigem controle seguro de acesso, persistência relacional bem estruturada e capacidade de gerenciar múltiplos usuários e coleções de itens de forma isolada. Este projeto resolve essa necessidade ao fornecer uma API completa, modularizada, com suporte a migrações e autenticação integrada.

---

## 🚀 Funcionalidades

* **Autenticação Segura:** Módulo completo de registro e login de usuários (`auth.py`, `user.py`).
* **Múltiplas Wishlists:** Capacidade de criar, gerenciar e organizar diferentes listas de desejos por usuário (`wishlist.py`).
* **Gerenciamento de Itens:** Adição, edição e controle detalhado de itens dentro de cada wishlist (`wishlist_item.py`).
* **Migrações de Banco de Dados:** Gerenciamento de versionamento do banco de dados utilizando **Alembic** (`migrations/`).
* **Validação e Schemas:** Estruturas dedicadas de validação e serialização de dados de entrada e saída.

---

## 📂 Estrutura do Repositório

* `wishlist_api/`
  * `controllers/` — Rotas e controladores da API (`auth.py`, `wishlist.py`, `wishlist_item.py`)
  * `models/` — Modelos de dados e mapeamento ORM (`user.py`, `wishlist.py`, `wishlist_item.py`)
  * `schemas/` — Esquemas de validação (`auth.py`, `wishlist.py`, `wishlist_item.py`, `common.py`)
  * `migrations/` — Scripts de migração e controle de versão do banco (Alembic)
  * `factory.py` — Fábrica de inicialização da aplicação Flask
  * `extensions.py` — Inicialização de extensões e plugins
  * `config.py` — Configurações e variáveis de ambiente
  * `main.py` — Ponto de entrada principal da API
  * `requirements.txt` — Dependências e bibliotecas Python
  * `README.md` — Documentação interna original

---

## 🛠️ Como Usar

### Pré-requisitos
* Ter o **Python** (versão 3.x) instalado na máquina.
* Gerenciador de pacotes `pip`.

### Passo a passo

1. Baixe e descompacte o arquivo do projeto (`3858.zip`).
2. Abra o terminal na pasta raiz `wishlist_api/`.
3. Instale as dependências listadas no arquivo `requirements.txt`:
   ```bash
   pip install -r requirements.txt
