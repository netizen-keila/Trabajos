class Producto:
    def __init__(self, id: int, nombre: str, precio: float, stock: int):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.izquierda = None
        self.derecha = None

class AlmacenBST:
    def __init__(self):
        self.raiz = None
        self.contador_id = 0 # Contador para IDs autoincrementales

    def obtener_siguiente_id(self):
        """Genera y devuelve el siguiente ID disponible para un nuevo producto."""
        self.contador_id += 1
        return self.contador_id

    def crear_producto(self, nuevo_producto: 'Producto'):
        """
        Inserta un nuevo producto en el BST basado en su ID.
        Si el árbol está vacío, el producto se convierte en la raíz.
        De lo contrario, llama a la función de inserción recursiva.
        """
        if self.raiz is None:
            self.raiz = nuevo_producto
            return True
        else:
            return self._insertar_recursivo(self.raiz, nuevo_producto)

    def _insertar_recursivo(self, nodo_actual: 'Producto', nuevo_producto: 'Producto'):
        """Función auxiliar recursiva para insertar el nodo."""
        
        # Caso 1: El ID es menor, intentar ir a la izquierda
        if nuevo_producto.id < nodo_actual.id:
            if nodo_actual.izquierda is None:
                # El espacio está vacío, insertamos aquí
                nodo_actual.izquierda = nuevo_producto
                return True
            else:
                # El espacio está ocupado, llamamos a la función con el nodo izquierdo
                return self._insertar_recursivo(nodo_actual.izquierda, nuevo_producto)

        # Caso 2: El ID es mayor, intentar ir a la derecha
        elif nuevo_producto.id > nodo_actual.id:
            if nodo_actual.derecha is None:
                # El espacio está vacío, insertamos aquí
                nodo_actual.derecha = nuevo_producto
                return True
            else:
                # El espacio está ocupado, llamamos a la función con el nodo derecho
                return self._insertar_recursivo(nodo_actual.derecha, nuevo_producto)

        # Caso 3: El ID ya existe (no permitido en este caso, IDs duplicados)
        else:
            # En una aplicación real, se lanzaría una excepción o se manejaría el error.
            print(f"Error: Producto con ID {nuevo_producto.id} ya existe.")
            return False

from typing import List

class ProductoPedido:
    def __init__(self, id_producto: int, cantidad: int):
        self.id_producto = id_producto
        self.cantidad = cantidad
        # No se almacena el precio/nombre aquí; se consultan al BST al procesar el pedido.

class Pedido:
    def __init__(self, id_pedido: int, productos: List[ProductoPedido], estado: str = "PENDIENTE"):
        self.id = id_pedido
        self.productos = productos
        self.estado = estado

class NodoPedido:
    def __init__(self, pedido: Pedido):
        self.pedido = pedido
        self.siguiente = None

class ListaPedidos:
    def __init__(self):
        self.cabeza = None
        self.contador_id = 0

    def crear_pedido(self, nuevo_pedido: Pedido):
        """Añade un pedido al final de la lista enlazada."""
        self.contador_id += 1
        nuevo_pedido.id = self.contador_id
        # ... Lógica para añadir un nuevo nodo al final de la lista
        
from pydantic import BaseModel
from typing import List, Optional

# Modelo para los datos de entrada al crear/actualizar un Producto
class ProductoBase(BaseModel):
    nombre: str
    precio: float
    stock: int

# Modelo para la respuesta de un Producto (incluye ID)
class ProductoResponse(ProductoBase):
    id: int

# Modelo para los productos dentro de un pedido
class ProductoPedidoBase(BaseModel):
    id_producto: int
    cantidad: int

# Modelo para los datos de entrada al crear un Pedido
class PedidoBase(BaseModel):
    productos: List[ProductoPedidoBase]

# Modelo para la respuesta de un Pedido (incluye ID y estado)
class PedidoResponse(PedidoBase):
    id: int
    estado: str
    
from fastapi import FastAPI, HTTPException

app = FastAPI()

# Inicializamos las estructuras de datos globales
ALMACEN = AlmacenBST()
PEDIDOS = ListaPedidos()

###  Endpoints de Productos (BST) ###

@app.post("/productos/", response_model=ProductoResponse)
def crear_producto_api(producto: ProductoBase):
    """Crea un producto y lo almacena en el BST."""
    # Simulación de ID autoincremental
    id_actual = ALMACEN.obtener_siguiente_id() 
    
    nuevo_producto = Producto(
        id=id_actual,
        nombre=producto.nombre,
        precio=producto.precio,
        stock=producto.stock
    )
    
    ALMACEN.crear_producto(nuevo_producto)
    return nuevo_producto

@app.get("/productos/{id_producto}", response_model=ProductoResponse)
def consultar_producto_api(id_producto: int):
    """Consulta un producto por ID en el BST."""
    producto = ALMACEN.consultar_producto(id_producto)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto

###  Endpoints de Pedidos (Lista Enlazada) ###

@app.post("/pedidos/", response_model=PedidoResponse)
def crear_pedido_api(pedido_data: PedidoBase):
    """Crea un nuevo pedido y lo almacena en la Lista Enlazada."""
    
    # Aquí deberías verificar que los IDs de los productos existan en el ALMACEN (BST)
    
    nuevo_pedido_obj = Pedido(
        id_pedido=0, # Se asigna el ID dentro de ListaPedidos
        productos=pedido_data.productos
    )
    PEDIDOS.crear_pedido(nuevo_pedido_obj)
    return nuevo_pedido_obj

@app.get("/pedidos/{id_pedido}", response_model=PedidoResponse)
def consultar_pedido_api(id_pedido: int):
    """Consulta información de pedido por ID en la Lista Enlazada."""
    pedido = PEDIDOS.consultar_pedido(id_pedido)
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido

@app.put("/pedidos/{id_pedido}", response_model=PedidoResponse)
def actualizar_pedido_api(id_pedido: int, pedido_data: PedidoBase):
    """Actualiza un pedido existente en la Lista Enlazada."""
    # ... Lógica para buscar el nodo y actualizarlo
    pass # Reemplazar con lógica

@app.delete("/pedidos/{id_pedido}", status_code=204)
def eliminar_pedido_api(id_pedido: int):
    """Elimina un pedido de la Lista Enlazada."""
    # ... Lógica para eliminar el nodo de la lista
    pass # Reemplazar con lógica

@app.get("/pedidos/", response_model=List[PedidoResponse])
def listar_pedidos_api():
    """Lista todos los pedidos de la Lista Enlazada."""
    return PEDIDOS.listar_todos() # Este método debe recorrer la lista y devolver todos los pedidos

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)