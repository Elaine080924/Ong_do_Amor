# ONG do Amor

Sistema web administrativo para apoiar a organização de animais, solicitações de adoção e doações de uma ONG de proteção animal.

> **Estado do projeto:** MVP acadêmico inicial. O código implementa as funções descritas abaixo, mas deve passar por testes, revisão de segurança e validação com a organização antes de ser usado com dados reais.

## Funcionalidades
- Primeiro acesso para criar a conta inicial de diretor.
- Login e encerramento de sessão.
- Painel com indicadores.
- Cadastro, consulta, busca e edição de animais.
- Situações dos animais: Disponível, Em processo de adoção e Adotado.
- Registro e acompanhamento de solicitações de adoção.
- Registro de doações financeiras e materiais.

## Tecnologias
Python 3.12, Flask, Flask-SQLAlchemy/SQLAlchemy, SQLite para desenvolvimento e PostgreSQL para implantação, HTML, CSS e Bootstrap 5.

## Executar no Windows 11
1. Instale Python 3.12 e Visual Studio Code.
2. Extraia o ZIP e abra a pasta `ong-do-amor` no VS Code.
3. No terminal do VS Code, crie o ambiente virtual:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Se o PowerShell bloquear a ativação, execute `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e tente novamente.
4. Instale as dependências:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Copie `.env.example` para `.env` e defina uma `SECRET_KEY` forte. Não publique o `.env`.
6. Inicie:

   ```powershell
   python app.py
   ```
7. Abra `http://127.0.0.1:5000` no navegador.
8. No primeiro acesso, abra `http://127.0.0.1:5000/criar-primeiro-usuario` e crie a conta do diretor. Essa rota fica indisponível depois que a primeira conta é criada.

## Banco de dados
Por padrão, o desenvolvimento usa SQLite e cria `ong_do_amor.db` automaticamente. Para PostgreSQL, configure `DATABASE_URL` com a URL de conexão do banco. Em produção, use HTTPS, `FLASK_ENV=production`, uma chave secreta forte e banco gerenciado.

## Publicar no GitHub
Crie um repositório público chamado `ong-do-amor` em https://github.com/new. Não inclua `.env`, senhas, chaves ou dados pessoais. Depois de criar o repositório, siga as instruções do GitHub para enviar uma pasta existente.

## Limitações e próximos passos importantes
- Este MVP ainda precisa de proteção CSRF, limitação de tentativas de login, política de redefinição de senha e testes automatizados antes de produção.
- O cadastro inicial de diretor é liberado apenas enquanto não existe usuário. Em implantação pública, restrinja essa configuração.
- A gestão de usuários/convites de voluntários ainda não tem tela; contas adicionais precisam ser provisionadas por procedimento administrativo seguro.
- Fotos são armazenadas como URL externa; o sistema não faz upload de imagens.
- Os dados de demonstração devem ser fictícios. Não use informações pessoais reais em testes acadêmicos.
- Faça backup do banco e revise permissões antes de qualquer uso real.

## Estrutura
```text
ong-do-amor/
├── app.py
├── requirements.txt
├── Procfile
├── .env.example
├── .gitignore
├── README.md
├── static/
│   └── style.css
└── templates/
```
## Implantação e monitoramento

O sistema foi publicado na plataforma Render, utilizando Gunicorn para executar a aplicação Flask e PostgreSQL como banco de dados de produção.

**Acesso público:** https://ong-do-amor.onrender.com

O monitoramento de disponibilidade é realizado pelo UptimeRobot, com verificações HTTP a cada 5 minutos e notificações por e-mail em caso de indisponibilidade.

A implantação foi validada por meio de testes de login, cadastro de animais, registro de adoções, registro de doações e persistência dos dados após atualização da página e novo acesso.

## Licença
Projeto acadêmico. Defina uma licença antes de aceitar contribuições ou redistribuir.
