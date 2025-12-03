# 🏗️ Arquitectura SOLID - NL-to-SQL Analyst

## Principios SOLID

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         PRINCIPIOS SOLID                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   S ─► Single Responsibility    (Una clase, una responsabilidad)       │
│   O ─► Open/Closed              (Abierto a extensión, cerrado a cambio)│
│   L ─► Liskov Substitution      (Subclases intercambiables)            │
│   I ─► Interface Segregation    (Interfaces pequeñas y específicas)    │
│   D ─► Dependency Inversion     (Depender de abstracciones)            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ARQUITECTURA SOLID DEL PROYECTO                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│                              ┌─────────────┐                           │
│                              │   FastAPI   │                           │
│                              │  (Router)   │                           │
│                              └──────┬──────┘                           │
│                                     │                                   │
│                                     ▼                                   │
│                         ┌─────────────────────┐                        │
│                         │    QueryService     │  (Orquestador)         │
│                         │                     │                        │
│                         │  - generator: IGen  │                        │
│                         │  - validator: IVal  │                        │
│                         │  - executor: IExec  │                        │
│                         │  - formatter: IFmt  │                        │
│                         └──────────┬──────────┘                        │
│                                    │                                    │
│          ┌─────────────┬──────────┼───────────┬─────────────┐         │
│          │             │          │           │             │         │
│          ▼             ▼          ▼           ▼             ▼         │
│   ┌────────────┐ ┌──────────┐ ┌────────┐ ┌──────────┐ ┌──────────┐   │
│   │ IGenerator │ │IValidator│ │IExecutor│ │IFormatter│ │ ILogger  │   │
│   │ (Interface)│ │(Interface)│ │(Interf.)│ │(Interface)│ │(Interface)│   │
│   └─────┬──────┘ └────┬─────┘ └────┬───┘ └────┬─────┘ └────┬─────┘   │
│         │             │            │          │            │         │
│         ▼             ▼            ▼          ▼            ▼         │
│   ┌──────────┐  ┌──────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐    │
│   │  Llama   │  │ Security │ │Postgres │ │ Natural │ │  File   │    │
│   │ Generator│  │ Validator│ │ Executor│ │Formatter│ │ Logger  │    │
│   ├──────────┤  ├──────────┤ ├─────────┤ ├─────────┤ ├─────────┤    │
│   │  OpenAI  │  │  Syntax  │ │  MySQL  │ │  JSON   │ │ Console │    │
│   │ Generator│  │ Validator│ │ Executor│ │Formatter│ │ Logger  │    │
│   ├──────────┤  ├──────────┤ ├─────────┤ └─────────┘ └─────────┘    │
│   │   Mock   │  │  Schema  │ │  Mock   │                            │
│   │ Generator│  │ Validator│ │ Executor│                            │
│   └──────────┘  └──────────┘ └─────────┘                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Estructura de Carpetas

```
app/
│
├── core/                           # 🎯 Interfaces y tipos base
│   ├── __init__.py
│   ├── interfaces.py               # Todas las interfaces ABC
│   ├── types.py                    # DTOs y tipos de datos
│   └── exceptions.py               # Excepciones personalizadas
│
├── generators/                     # 🧠 S: Solo generación de SQL
│   ├── __init__.py
│   ├── base.py                     # IGenerator (interface)
│   ├── llama_generator.py          # Implementación Llama
│   ├── openai_generator.py         # Implementación OpenAI
│   └── mock_generator.py           # Para tests
│
├── validators/                     # ✅ S: Solo validación
│   ├── __init__.py
│   ├── base.py                     # IValidator (interface)
│   ├── security_validator.py       # Valida palabras prohibidas
│   ├── syntax_validator.py         # Valida sintaxis SQL
│   ├── schema_validator.py         # Valida tablas existentes
│   └── composite_validator.py      # Combina validadores
│
├── executors/                      # 🗄️ S: Solo ejecución en BD
│   ├── __init__.py
│   ├── base.py                     # IExecutor (interface)
│   ├── postgres_executor.py        # Implementación PostgreSQL
│   └── mock_executor.py            # Para tests
│
├── formatters/                     # 📝 S: Solo formateo de respuesta
│   ├── __init__.py
│   ├── base.py                     # IFormatter (interface)
│   ├── natural_formatter.py        # Respuesta en lenguaje natural
│   └── json_formatter.py           # Respuesta en JSON
│
├── services/                       # 🔧 Orquestación de componentes
│   ├── __init__.py
│   └── query_service.py            # QueryService (usa interfaces)
│
├── config/                         # ⚙️ Configuración
│   ├── __init__.py
│   ├── settings.py                 # Variables de entorno
│   └── dependencies.py             # Inyección de dependencias
│
└── main.py                         # 🚀 Entry point FastAPI
```

---

## Principio S - Single Responsibility

> **"Cada clase tiene UNA sola razón para cambiar"**

```python
# ✅ CORRECTO: Cada clase hace UNA cosa

class LlamaGenerator:
    """SOLO genera SQL usando modelo Llama"""
    def generate(self, question: str, schema: str) -> str:
        pass

class SecurityValidator:
    """SOLO valida que el SQL no tenga operaciones peligrosas"""
    def validate(self, sql: str) -> ValidationResult:
        pass

class PostgresExecutor:
    """SOLO ejecuta queries en PostgreSQL"""
    def execute(self, sql: str) -> QueryResult:
        pass

class NaturalFormatter:
    """SOLO convierte resultados a lenguaje natural"""
    def format(self, result: QueryResult) -> str:
        pass
```

```
# ❌ INCORRECTO: Una clase que hace todo

class SQLAssistant:
    def process(self, question):
        sql = self.generate(question)      # Genera
        self.validate(sql)                  # Valida
        result = self.execute(sql)          # Ejecuta
        return self.format(result)          # Formatea
        # Si algo cambia, toda la clase se modifica
```

---

## Principio O - Open/Closed

> **"Abierto a extensión, cerrado a modificación"**

```python
# Interface base (CERRADA a modificación)
class IGenerator(ABC):
    @abstractmethod
    def generate(self, question: str, schema: str) -> str:
        pass

# Implementaciones (ABIERTAS a extensión)
class LlamaGenerator(IGenerator):
    def generate(self, question: str, schema: str) -> str:
        return self.model.generate(question)

class OpenAIGenerator(IGenerator):
    def generate(self, question: str, schema: str) -> str:
        return openai.chat.completions.create(...)

class ClaudeGenerator(IGenerator):  # 🆕 Nueva implementación
    def generate(self, question: str, schema: str) -> str:
        return anthropic.messages.create(...)

# ✅ Puedo agregar nuevos generadores SIN modificar código existente
```

```
┌─────────────────────────────────────────────────────────────────┐
│                     EXTENSIBILIDAD                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   IGenerator (Interface)                                        │
│        │                                                        │
│        ├──► LlamaGenerator     (actual)                        │
│        ├──► OpenAIGenerator    (alternativa)                   │
│        ├──► ClaudeGenerator    (futuro)                        │
│        └──► MockGenerator      (testing)                       │
│                                                                 │
│   Para agregar GPT-5:                                           │
│   1. Crear GPT5Generator(IGenerator)                           │
│   2. NO tocar ninguna otra clase ✅                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Principio L - Liskov Substitution

> **"Las subclases deben ser sustituibles por sus clases base"**

```python
class QueryService:
    def __init__(self, generator: IGenerator):
        self.generator = generator
    
    def process(self, question: str) -> str:
        # Funciona con CUALQUIER implementación de IGenerator
        return self.generator.generate(question, self.schema)

# ✅ Todas las implementaciones son intercambiables
service1 = QueryService(LlamaGenerator())     # Funciona
service2 = QueryService(OpenAIGenerator())    # Funciona
service3 = QueryService(MockGenerator())      # Funciona (tests)
```

```
┌─────────────────────────────────────────────────────────────────┐
│                    SUSTITUCIÓN                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   QueryService                                                  │
│        │                                                        │
│        │  generator: IGenerator  ◄─── Cualquier implementación │
│        │                                                        │
│   En producción:  QueryService(LlamaGenerator())               │
│   En testing:     QueryService(MockGenerator())                │
│   En desarrollo:  QueryService(OpenAIGenerator())              │
│                                                                 │
│   ✅ El servicio NO sabe cuál usa, solo que cumple el contrato │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Principio I - Interface Segregation

> **"Interfaces pequeñas y específicas, no monolíticas"**

```python
# ❌ INCORRECTO: Interface gigante
class ISQLProcessor(ABC):
    @abstractmethod
    def generate(self): pass
    @abstractmethod
    def validate(self): pass
    @abstractmethod
    def execute(self): pass
    @abstractmethod
    def format(self): pass
    @abstractmethod
    def log(self): pass
    @abstractmethod
    def cache(self): pass

# ✅ CORRECTO: Interfaces pequeñas y específicas
class IGenerator(ABC):
    @abstractmethod
    def generate(self, question: str, schema: str) -> str:
        pass

class IValidator(ABC):
    @abstractmethod
    def validate(self, sql: str) -> ValidationResult:
        pass

class IExecutor(ABC):
    @abstractmethod
    def execute(self, sql: str) -> QueryResult:
        pass

class IFormatter(ABC):
    @abstractmethod
    def format(self, result: QueryResult) -> str:
        pass
```

```
┌─────────────────────────────────────────────────────────────────┐
│                 SEGREGACIÓN DE INTERFACES                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ❌ Interface monolítica:                                      │
│   ┌─────────────────────────────────────────┐                  │
│   │ ISQLProcessor                           │                  │
│   │  - generate()                           │                  │
│   │  - validate()                           │                  │
│   │  - execute()                            │                  │
│   │  - format()                             │                  │
│   │  - log()                                │                  │
│   │  - cache()                              │                  │
│   └─────────────────────────────────────────┘                  │
│   Problema: Obliga a implementar TODO                          │
│                                                                 │
│   ✅ Interfaces segregadas:                                     │
│   ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ │
│   │ IGenerator │ │ IValidator │ │ IExecutor  │ │ IFormatter │ │
│   │ generate() │ │ validate() │ │ execute()  │ │ format()   │ │
│   └────────────┘ └────────────┘ └────────────┘ └────────────┘ │
│   Ventaja: Implementa SOLO lo que necesitas                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Principio D - Dependency Inversion

> **"Depender de abstracciones, no de implementaciones"**

```python
# ❌ INCORRECTO: Depende de clases concretas
class QueryService:
    def __init__(self):
        self.generator = LlamaGenerator()      # ❌ Acoplado
        self.validator = SecurityValidator()    # ❌ Acoplado
        self.executor = PostgresExecutor()      # ❌ Acoplado

# ✅ CORRECTO: Depende de interfaces (Inyección de Dependencias)
class QueryService:
    def __init__(
        self,
        generator: IGenerator,       # ✅ Interface
        validator: IValidator,       # ✅ Interface
        executor: IExecutor,         # ✅ Interface
        formatter: IFormatter        # ✅ Interface
    ):
        self.generator = generator
        self.validator = validator
        self.executor = executor
        self.formatter = formatter
```

```
┌─────────────────────────────────────────────────────────────────┐
│               INYECCIÓN DE DEPENDENCIAS                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Alto nivel (QueryService)                                     │
│        │                                                        │
│        │  NO conoce implementaciones concretas                 │
│        │  Solo conoce INTERFACES                               │
│        │                                                        │
│        ▼                                                        │
│   ┌─────────────────────────────────────────┐                  │
│   │           INTERFACES (Abstracciones)    │                  │
│   │  IGenerator, IValidator, IExecutor...   │                  │
│   └─────────────────────────────────────────┘                  │
│        ▲                                                        │
│        │                                                        │
│   Bajo nivel (Implementaciones)                                │
│   LlamaGenerator, PostgresExecutor, etc.                       │
│                                                                 │
│   La "inversión": Alto nivel NO depende de bajo nivel          │
│                   Ambos dependen de abstracciones              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Container de Dependencias

```python
# config/dependencies.py

from dependency_injector import containers, providers

class Container(containers.DeclarativeContainer):
    """Container de inyección de dependencias"""
    
    config = providers.Configuration()
    
    # Generador
    generator = providers.Singleton(
        LlamaGenerator,
        model_path=config.model_path
    )
    
    # Validadores
    security_validator = providers.Singleton(SecurityValidator)
    syntax_validator = providers.Singleton(SyntaxValidator)
    
    composite_validator = providers.Singleton(
        CompositeValidator,
        validators=[security_validator, syntax_validator]
    )
    
    # Executor
    executor = providers.Singleton(
        PostgresExecutor,
        connection_string=config.database_url
    )
    
    # Formatter
    formatter = providers.Singleton(NaturalFormatter)
    
    # Servicio principal
    query_service = providers.Factory(
        QueryService,
        generator=generator,
        validator=composite_validator,
        executor=executor,
        formatter=formatter
    )
```

---

## Flujo de una Petición

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        FLUJO DE UNA PETICIÓN                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   Usuario: "¿Cuántos clientes hay de Chile?"                           │
│                          │                                              │
│                          ▼                                              │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                     FastAPI Router                               │  │
│   │   POST /api/query                                                │  │
│   └───────────────────────────┬─────────────────────────────────────┘  │
│                               │                                         │
│                               ▼                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                     QueryService                                 │  │
│   │   (Orquesta los componentes usando interfaces)                  │  │
│   └───────────────────────────┬─────────────────────────────────────┘  │
│                               │                                         │
│           ┌───────────────────┼───────────────────┐                    │
│           │                   │                   │                    │
│           ▼                   ▼                   ▼                    │
│   ┌───────────────┐   ┌───────────────┐   ┌───────────────┐           │
│   │  IGenerator   │   │  IValidator   │   │  IExecutor    │           │
│   │               │   │               │   │               │           │
│   │ "SELECT COUNT │   │ ✅ SQL seguro │   │ Ejecuta en    │           │
│   │  (*) FROM     │   │ ✅ Sintaxis OK│   │ PostgreSQL    │           │
│   │  customers    │   │ ✅ Tablas OK  │   │               │           │
│   │  WHERE country│   │               │   │ Resultado: 15 │           │
│   │  = 'Chile';"  │   │               │   │               │           │
│   └───────────────┘   └───────────────┘   └───────────────┘           │
│                               │                                         │
│                               ▼                                         │
│                       ┌───────────────┐                                │
│                       │  IFormatter   │                                │
│                       │               │                                │
│                       │ "Hay 15       │                                │
│                       │  clientes de  │                                │
│                       │  Chile"       │                                │
│                       └───────────────┘                                │
│                               │                                         │
│                               ▼                                         │
│   Respuesta: {"answer": "Hay 15 clientes de Chile", "sql": "..."}     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Beneficios de Esta Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           BENEFICIOS                                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ✅ TESTEABLE                                                          │
│      - Usa MockGenerator, MockExecutor en tests                        │
│      - Cada componente se testea aislado                               │
│                                                                         │
│   ✅ MANTENIBLE                                                         │
│      - Cambiar BD: solo toca PostgresExecutor                          │
│      - Cambiar modelo: solo toca LlamaGenerator                        │
│      - No hay efectos secundarios                                      │
│                                                                         │
│   ✅ EXTENSIBLE                                                         │
│      - Agregar OpenAI: crear OpenAIGenerator, nada más                 │
│      - Agregar MySQL: crear MySQLExecutor, nada más                    │
│                                                                         │
│   ✅ ESCALABLE                                                          │
│      - Cada componente puede escalar independiente                     │
│      - Fácil de distribuir en microservicios                           │
│                                                                         │
│   ✅ PROFESIONAL                                                        │
│      - Impresiona en entrevistas técnicas                              │
│      - Demuestra conocimiento de patrones de diseño                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Testing con Mocks

```python
# tests/test_query_service.py

def test_query_service_generates_correct_sql():
    # Arrange - Usar mocks
    mock_generator = MockGenerator(returns="SELECT COUNT(*) FROM customers;")
    mock_validator = MockValidator(returns=ValidationResult(is_valid=True))
    mock_executor = MockExecutor(returns=QueryResult(rows=[{"count": 50}]))
    mock_formatter = MockFormatter(returns="Hay 50 clientes")
    
    service = QueryService(
        generator=mock_generator,
        validator=mock_validator,
        executor=mock_executor,
        formatter=mock_formatter
    )
    
    # Act
    result = service.process("¿Cuántos clientes hay?")
    
    # Assert
    assert result == "Hay 50 clientes"
    assert mock_generator.was_called_with("¿Cuántos clientes hay?")
```

---

## Checklist de Implementación

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    CHECKLIST DE IMPLEMENTACIÓN                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   FASE 1: Core (Interfaces)                                            │
│   [ ] Crear core/interfaces.py con IGenerator, IValidator, etc.        │
│   [ ] Crear core/types.py con DTOs (ValidationResult, QueryResult)     │
│   [ ] Crear core/exceptions.py con excepciones personalizadas          │
│                                                                         │
│   FASE 2: Implementaciones                                              │
│   [ ] Crear generators/llama_generator.py                              │
│   [ ] Crear validators/security_validator.py                           │
│   [ ] Crear validators/syntax_validator.py                             │
│   [ ] Crear executors/postgres_executor.py                             │
│   [ ] Crear formatters/natural_formatter.py                            │
│                                                                         │
│   FASE 3: Orquestación                                                  │
│   [ ] Crear services/query_service.py                                  │
│   [ ] Crear config/dependencies.py (contenedor DI)                     │
│                                                                         │
│   FASE 4: Testing                                                       │
│   [ ] Crear mocks para cada interface                                  │
│   [ ] Tests unitarios por componente                                   │
│   [ ] Tests de integración                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

*Última actualización: Diciembre 2024*
