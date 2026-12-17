# Etapa 1 — Fundamentos técnicos

## Índice

- [Python](#python)
- [Django / DRF](#django--drf)
- [API REST](#api-rest)

---

## Python

### 1. `list`, `tuple`, `set`, `dict`

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| `list` | Colección ordenada y mutable | `[1, 2, 3]` |
| `tuple` | Ordenada e inmutable (no se puede cambiar después de creada) | `(1, 2, 3)` |
| `set` | Colección no ordenada, sin duplicados | `{1, 2, 3}` |
| `dict` | Pares clave-valor | `{"nombre": "Kevin"}` |

### 2. `==` vs `is`

- `==` compara **valores** (¿son iguales?).
- `is` compara **identidad** (¿son el mismo objeto en memoria?).

```python
a = [1, 2]
b = [1, 2]
a == b  # True (mismo contenido)
a is b  # False (objetos distintos en memoria)
```

### 3. Tipado dinámico

Python no exige declarar el tipo de una variable; el tipo se determina en tiempo de ejecución y puede cambiar:

```python
x = 5        # int
x = "hola"   # ahora str, sin error
```

### 4. Excepciones

Una excepción es un error que ocurre durante la ejecución. Se maneja con `try/except`:

```python
try:
    resultado = 10 / 0
except ZeroDivisionError as e:
    print(f"Error: {e}")
```

**Buenas prácticas:**
- Capturar excepciones específicas (no usar `except:` genérico).
- Usar `finally` para limpieza.
- Usar `raise` para relanzar o crear excepciones personalizadas.

### 5. Decorador

Una función que envuelve a otra para agregarle comportamiento sin modificar su código:

```python
def log_tiempo(func):
    def wrapper(*args, **kwargs):
        print(f"Ejecutando {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_tiempo
def saludar():
    print("Hola")
```

> Django los usa mucho: `@api_view`, `@login_required`, etc.

### 6. Copia superficial vs profunda

- **Copia superficial** (`copy.copy()`): copia el objeto contenedor, pero los objetos internos siguen siendo referencias compartidas.
- **Copia profunda** (`copy.deepcopy()`): copia el objeto y todos sus objetos internos recursivamente, sin compartir referencias.

```python
import copy

original = [[1, 2], [3, 4]]
superficial = copy.copy(original)
profunda = copy.deepcopy(original)

superficial[0][0] = 99  # también afecta a "original"
profunda[0][0] = 99     # NO afecta a "original"
```

### 7. Argumento por defecto mutable (trampa clásica)

```python
def agregar(item, lista=[]):  # ¡PELIGRO!
    lista.append(item)
    return lista
```

La lista por defecto se crea **una sola vez** cuando se define la función, no cada vez que se llama. Por eso se comparte entre llamadas y acumula datos de forma inesperada.

**Solución:**

```python
def agregar(item, lista=None):
    if lista is None:
        lista = []
    lista.append(item)
    return lista
```

### 8. Comprensión de listas

Forma compacta de crear listas:

```python
cuadrados = [x**2 for x in range(5)]  # [0, 1, 4, 9, 16]
pares = [x for x in range(10) if x % 2 == 0]
```

### 9. Type hints

Anotaciones de tipo (no obligatorias y no se validan en runtime) que mejoran la legibilidad, ayudan al autocompletado del editor y permiten detectar errores con herramientas como `mypy`:

```python
def sumar(a: int, b: int) -> int:
    return a + b
```

### Ejercicio de Python

```python
def obtener_duplicados(items):
    vistos = set()
    duplicados = []
    for item in items:
        if item in vistos and item not in duplicados:
            duplicados.append(item)
        vistos.add(item)
    return duplicados

print(obtener_duplicados([1, 2, 3, 2, 4, 1, 5]))  # [2, 1]
```

> **Nota:** el enunciado esperaba `[1, 2]`, pero esta lógica devuelve los duplicados en el orden en que se **detectan**, que es `[2, 1]` (el 2 se repite antes que el 1). Si se necesita exactamente el orden de primera aparición original, se ajusta el criterio.

---

## Django / DRF

### 1. ORM

Traduce clases Python (modelos) a tablas SQL, permitiendo hacer consultas con métodos Python en vez de SQL crudo.

### 2. `ForeignKey` / `OneToOneField` / `ManyToManyField`

| Relación | Tipo | Ejemplo |
|----------|------|---------|
| `ForeignKey` | Muchos a uno | Muchos `Treatment` → un `Patient` |
| `OneToOneField` | Uno a uno | `Patient` → `PatientProfile` |
| `ManyToManyField` | Muchos a muchos | `Treatment` ↔ `Doctor` (un tratamiento con varios doctores) |

### 3. `select_related()` vs `prefetch_related()`

- **`select_related()`**: hace un `JOIN` SQL en una sola query. Se usa para relaciones `ForeignKey` / `OneToOne`.
- **`prefetch_related()`**: hace queries separadas y las une en Python. Se usa para `ManyToMany` o relaciones inversas (ej: tratamientos de un paciente).

### 4. Migración

Archivo que describe cambios en el esquema de la base de datos (crear tabla, agregar columna, etc.). Se genera con `makemigrations` y se aplica con `migrate`.

### 5. `Serializer` vs `ModelSerializer`

- **`Serializer`**: se define manualmente cada campo y su validación.
- **`ModelSerializer`**: genera automáticamente los campos a partir de un modelo, ahorrando código repetido.

### 6. ViewSet

Agrupa la lógica de varias vistas relacionadas (`list`, `create`, `retrieve`, `update`, `delete`) en una sola clase, y se conecta con rutas automáticas mediante un `Router`.

### 7. Autenticación vs Autorización

- **Autenticación:** ¿quién eres? (verificar identidad, ej: login/token).
- **Autorización:** ¿qué puedes hacer? (verificar permisos, ej: solo admin puede borrar).

### 8. Middleware

Capa de código que procesa cada request/response de forma global, antes de llegar a la vista o antes de salir al cliente (ej: autenticación, CORS, logging).

### 9. Problema N+1

Ocurre cuando, para mostrar una lista de N elementos, se ejecuta 1 query para traer la lista y luego N queries adicionales (una por cada elemento) para traer datos relacionados, en vez de traerlo todo en 1-2 queries con `select_related` / `prefetch_related`.

---

## API REST

### 1. Métodos HTTP

| Método | Uso |
|--------|-----|
| `GET` | Leer un recurso |
| `POST` | Crear un recurso nuevo |
| `PUT` | Reemplazar completamente un recurso existente |
| `PATCH` | Actualizar parcialmente un recurso |
| `DELETE` | Eliminar un recurso |

### 2. `PUT` vs `PATCH`

- `PUT` requiere enviar el objeto completo (reemplaza todo).
- `PATCH` solo envía los campos a modificar.

### 3. Idempotencia

Una operación es idempotente si ejecutarla una o varias veces produce el mismo resultado final. `GET`, `PUT` y `DELETE` son idempotentes; `POST` normalmente no lo es (cada llamada crea un recurso nuevo).

### 4. Códigos HTTP

| Situación | Código |
|-----------|--------|
| Creación exitosa | `201 Created` |
| Solicitud inválida | `400 Bad Request` |
| No autenticado | `401 Unauthorized` |
| No autorizado | `403 Forbidden` |
| Recurso inexistente | `404 Not Found` |
| Error interno | `500 Internal Server Error` |

### 5. Paginación y filtros

En DRF:
- **Paginación:** `PageNumberPagination` (o `LimitOffsetPagination`), a nivel global o por vista.
- **Filtros:** `django-filter` (`DjangoFilterBackend`) o `SearchFilter` / `OrderingFilter`.

### 6. Proteger un endpoint

Con clases de permisos (`IsAuthenticated`, `IsAdminUser`) y autenticación (Token, Session, JWT), definidas en `permission_classes` y `authentication_classes`.

### 7. Manejo de errores en una API

Capturar excepciones y devolver respuestas JSON consistentes con el código HTTP apropiado, usando:
- `try/except`.
- Validaciones en el serializer (que devuelven `400` automáticamente).
- Un `exception_handler` personalizado en DRF para formatear los errores de forma uniforme.