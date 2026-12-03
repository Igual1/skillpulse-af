# SkillPulse AI

Plataforma inteligente de capacitação corporativa para avaliação de competências, recomendação personalizada de cursos com RAG, coordenação por agentes de IA e acompanhamento da evolução e do treinamento de modelos — desenvolvida com Front-end, API Gateway, Back-end em Spring Boot (Arquitetura Hexagonal / Spring AI), serviço em FastAPI (ML / RAG / Agentes), PostgreSQL e RabbitMQ, orquestrada via Docker Compose.

## Como Executar

A aplicação deve ser iniciada com um único comando a partir da raiz do repositório:

```bash
docker compose up --build
```

Após a inicialização dos contêineres, acesse o painel da aplicação em `http://localhost:3000`.

---

## Contexto do Problema e Requisitos

### Visão Geral
O **SkillPulse AI** apoia a formação contínua de colaboradores em uma empresa de educação corporativa com equipe técnica reduzida, equilibrando baixo custo e complexidade operacional (**RNF05**) com evolução independente dos componentes de IA (**RNF04**).

### Requisitos Funcionais (Estudo de Caso 1)
* **RF01:** Permitir o cadastro e a consulta de colaboradores e cursos.
* **RF02:** Classificar o nível de competência do colaborador utilizando Machine Learning (ML).
* **RF03:** Recomendar cursos utilizando informações recuperadas de documentos institucionais por Retrieval-Augmented Generation (RAG).
* **RF04:** Permitir que agentes de IA coordenem atividades de orientação e acompanhamento, com autorização do usuário.
* **RF05:** Permitir que o usuário acompanhe o andamento das solicitações de treinamento de modelos.

### Requisitos Não Funcionais (Estudo de Caso 1)
* **RNF01:** Responder a 95% das consultas de classificação em até 2 segundos, sob carga de 300 usuários simultâneos.
* **RNF02:** Continuar aceitando solicitações de treinamento quando o serviço de ML estiver temporariamente indisponível.
* **RNF03:** Proteger os dados pessoais e controlar o acesso dos agentes às informações e ferramentas.
* **RNF04:** Permitir a evolução independente dos componentes de IA, sem comprometer as funcionalidades de cadastro e consulta.
* **RNF05:** Manter custos de infraestrutura e operação compatíveis com uma equipe técnica reduzida.

### Requisitos Inéditos da AF e Divisão da Equipe
Os requisitos inéditos definidos no documento de referência (`AF_Facens_v3.pdf`) foram divididos igualmente entre os três integrantes (2 requisitos por integrante), com desenvolvimento em branch própria, Pull Request e aprovação do Tech Lead para a `main`:

| Integrante | RA | Requisitos inéditos implementados e documentados |
| :--- | :--- | :--- |
| **[Nome Completo 1]** | **[RA 1]** | **[Requisito inédito 1]**; **[Requisito inédito 2]** |
| **[Nome Completo 2]** | **[RA 2]** | **[Requisito inédito 3]**; **[Requisito inédito 4]** |
| **[Nome Completo 3]** | **[RA 3]** | **[Requisito inédito 5]**; **[Requisito inédito 6]** |

---

## Arquitetura C4

### Nível 1 — Diagrama de Contexto do Sistema
Mostra os usuários da plataforma, o sistema **SkillPulse AI** e as fontes/serviços de apoio de IA e documentos institucionais.

```mermaid
flowchart LR
    Colab["Colaborador / Usuário\n(Avaliações, Cursos, Evolução)"]
    Gestor["Gestor / Administrador\n(Catálogo e Acompanhamento)"]
    Docs["Base de Documentos Institucionais\n(Materiais para RAG)"]
    LLM["Provedor de IA / Modelos\n(LLM / Embeddings / Agentes)"]

    subgraph SkillPulse["SkillPulse AI"]
        Sistema["Plataforma SkillPulse AI\n(Web, Gateway, Negócio, ML, RAG e Agentes)"]
    end

    Colab -->|"Usa via navegador (HTTP/REST)"| Sistema
    Gestor -->|"Gerencia e acompanha (HTTP/REST)"| Sistema
    Sistema -->|"Recupera contexto documental (RAG)"| Docs
    Sistema -->|"Consulta / orquestra recursos de IA"| LLM
```

### Nível 2 — Diagrama de Contêineres e Limites de Implantação
Representa os contêineres executados dentro do limite de implantação do **Docker Compose** (`docker compose up --build`), os bancos de dados, os mecanismos de comunicação e a integração de negócio com ML, RAG e agentes de IA.

```mermaid
flowchart TB
    User["Colaborador / Gestor\n(Navegador)"]

    subgraph DockerHost["Limite de Implantação — Docker Compose (docker compose up --build)"]
        FE["Frontend Web\n(Interface do usuário :3000)"]
        GW["API Gateway (Node.js)\n(Roteamento e proxy, ex.: /ml/*)"]
        BE["Backend Negócio & IA\n(Spring Boot + Spring AI + Hexagonal)"]
        ML["Serviço ML / RAG / Agentes\n(FastAPI / Python)"]
        DB[("PostgreSQL\n(Dados transacionais e domínios)")]
        MQ[["RabbitMQ\n(Mensageria / Filas e Eventos)"]]
    end

    User -->|"HTTP (ex.: :3000)"| FE
    FE -->|"REST síncrono"| GW
    GW -->|"REST síncrono (ex.: /ml/* com strip)"| ML
    GW -->|"REST síncrono"| BE
    BE -->|"Leitura/Escrita (JDBC/JPA)"| DB
    BE -->|"REST síncrono / Orquestração"| ML
    BE <-->|"AMQP assíncrono\n(Solicitações e status de treino)"| MQ
    ML <-->|"AMQP assíncrono\n(Consumo de treino e atualização)"| MQ
    ML -.->|"Consulta base/índice RAG e\ncoordenação de agentes (com autorização)"| ML
```

### Nível 3 — Diagrama de Componentes
Detalha os principais módulos internos de cada serviço principal.

```mermaid
flowchart TB
    subgraph GWComp["API Gateway (Node.js)"]
        R1["Roteador de Rotas (/ml/*, /health, APIs)"]
        R2["Normalização de Path e Headers"]
    end

    subgraph BEComp["Backend Spring Boot (Hexagonal / Spring AI)"]
        C1["Adaptadores de Entrada\n(Controllers REST / Consumers AMQP)"]
        C2["Casos de Uso e Domínio\n(Colaboradores, Cursos, Avaliações, Treino, Autorização de Agentes)"]
        C3["Adaptadores de Saída\n(Repositórios PostgreSQL, Publisher RabbitMQ, Cliente ML/RAG/AI)"]
    end

    subgraph MLComp["Serviço FastAPI (ML / RAG / Agentes)"]
        M1["Endpoints REST\n(Classificação de Competência, Consulta RAG, Agentes)"]
        M2["Pipeline de ML e RAG\n(Inferência, Recuperação Documental, Coordenação)"]
        M3["Worker Assíncrono\n(Processamento de Treinamento e Progresso)"]
    end

    R1 --> R2 --> C1
    R2 --> M1
    C1 --> C2 --> C3
    M1 --> M2
    M3 --> M2
```

### Nível 4 — Organização de Código e Estrutura de Diretórios
A organização do repositório separa claramente responsabilidades e infraestrutura:

* `frontend/`: Interface web da aplicação (`index.html`, `Dockerfile`).
* `api-gateway/`: Gateway em Node.js (`server.js`, `package.json`, `Dockerfile`) responsável pelo roteamento e encaminhamento de requisições.
* `backend-spring/`: Aplicação em Java / Spring Boot (`pom.xml`, `Dockerfile`, `src/`) estruturada em camadas/módulos alinhados à Arquitetura Hexagonal e integração com Spring AI.
* `ml-service-fastapi/`: Serviço em Python / FastAPI (`Dockerfile`, `src/` ou módulos da aplicação) para classificação via ML, recuperação via RAG, coordenação por agentes e processamento de treinamento.
* `docs/`: Documentação complementar e artefatos de apoio do projeto.
* `docker-compose.yml`: Definição de rede, volumes, dependências e build de todos os contêineres para execução com `docker compose up --build`.

---

## Decisões Arquiteturais

### Microsserviços e API Gateway
* **Serviços independentes:** Separar o núcleo de negócio em Java/Spring Boot do serviço de IA/ML em Python/FastAPI permite utilizar o ecossistema científico/ML do Python sem acoplar dependências pesadas ao domínio transacional, favorecendo a evolução independente (**RNF04**).
* **API Gateway:** Centraliza o ponto de entrada para o front-end, gerencia o roteamento (como o encaminhamento de rotas `/ml/*` para o serviço FastAPI) e reduz o acoplamento do cliente aos endereços internos dos serviços.

### Arquitetura Hexagonal (Ports and Adapters)
* O **domínio** e os **casos de uso** ficam no centro da aplicação, livres de detalhes de framework, protocolo ou banco de dados.
* **Portas** definem contratos de entrada e saída; **Adaptadores** implementam a integração com HTTP/REST, persistência no PostgreSQL, mensageria no RabbitMQ e serviços de IA/ML/RAG.
* Isso facilita testes, manutenção e inclusão de novos requisitos sem contaminar as regras de negócio.

### Comunicação Síncrona vs. Assíncrona
* **REST (Síncrona):** Utilizado quando o usuário precisa de resposta imediata e baixa latência, como verificações de saúde (`/health`), cadastros e consultas (**RF01**) e consultas de classificação de competência (**RF02**, **RNF01**).
* **RabbitMQ (Assíncrona):** Utilizado em operações de maior custo computacional, atualização de estado ou que exigem resiliência contra indisponibilidade temporária, como solicitações de treinamento de modelos e acompanhamento do andamento (**RF05**, **RNF02**). Se o serviço de ML estiver temporariamente indisponível, as mensagens permanecem na fila e podem ser processadas após a recuperação sem perda imediata da solicitação.

### Requisitos Arquiteturalmente Significativos (ASRs)
1. **RNF01 (Latência e concorrência na classificação):** Impulsiona rotas diretas e enxutas no Gateway/serviço de inferência, evitando gargalos síncronos desnecessários durante a classificação.
2. **RNF02 (Resiliência na fila de treinamento):** Impulsiona o uso de mensageria assíncrona (**RabbitMQ**) entre a solicitação de treinamento e a execução do modelo, absorvendo indisponibilidades temporárias do serviço de ML.
3. **RNF03 / RNF04 (Segurança de dados, controle de agentes e evolução independente):** Impulsionam a separação de responsabilidades entre domínio de negócio e componentes de IA, o controle explícito de autorização antes da ação de agentes (**RF04**) e o isolamento de dados sensíveis.

### Registro de Decisão Arquitetural (ADR Resumido)
* **Contexto:** Necessidade de entregar uma plataforma de capacitação corporativa com Spring Boot, Spring AI, FastAPI, RAG, agentes de IA, REST e RabbitMQ, com equipe reduzida, baixo custo operacional e evolução independente dos recursos de IA.
* **Decisão:** Adotar uma arquitetura híbrida de serviços especializados (API Gateway + Spring Boot Hexagonal/Spring AI + serviço FastAPI de ML/RAG/Agentes + PostgreSQL + RabbitMQ) orquestrada por Docker Compose.
* **Justificativa:** Mantém o núcleo de negócio coeso e de baixa complexidade operacional (**RNF05**), isola cargas de ML/RAG para evolução independente (**RNF04**) e combina REST (resposta imediata) com RabbitMQ (desacoplamento e resiliência em treinamentos).
* **Consequência / Trade-off:** Introduz maior complexidade de rede, configuração de contêineres e consistência eventual nos fluxos assíncronos em comparação a um monolito simples, exigindo padronização de contratos e observabilidade básica.

---

## Limitações
* Execução focada em ambiente local/acadêmico via **Docker Compose**, sem cluster de produção ou auto-escalonamento testado em carga real de 300 usuários simultâneos.
* Controles de autenticação, autorização fina e proteção de dados pessoais (**RNF03**) simplificados para o escopo da avaliação.
* Base documental de RAG, modelos/simulações de ML e testes automatizados de integração/carga limitados ao escopo do projeto.
