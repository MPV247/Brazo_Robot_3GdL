# Diseño, Programación y Control de Brazo Robótico de 3 Gdl

[![Onshape](https://img.shields.io/badge/Onshape-CAD-1B5E20?style=for-the-badge)](https://www.onshape.com/)
[![ROS 2](https://img.shields.io/badge/ROS_2-Humble-22314E?style=for-the-badge&logo=ros&logoColor=white)](https://docs.ros.org/en/humble/index.html)
[![MoveIt](https://img.shields.io/badge/MoveIt-2-00549F?style=for-the-badge&logo=ros&logoColor=white)](https://moveit.picknik.ai/humble/index.html)


<p align="center">
  <img src="Pictures/modelo_3D_rviz.png" width="550" alt="Modelo 3D en RViz">
  <br>
  <em>Modelo integrado en RViz</em>
</p>

---
## Tabla de Contenidos

- [Requisitos del Sistema](#requisitos-del-sistema)
- [Diseño CAD](#diseño-cad)
- [Modelo URDF](#modelo-urdf)
- [MoveIt](#moveit)
---

## Requisitos del Sistema

---

## Diseño CAD

--- 
## Modelo URDF

---
### Instalación en ROS 2 Humble

```bash
sudo apt update
sudo apt install ros-humble-moveit
```

### MoveIt Setup Assistant

MoveIt Setup Assistant es una herramienta gráfica que te guía paso a paso para configurar un robot a partir de su archivo URDF y generar el paquete de configuración de MoveIt. Con él defines elementos clave como la matriz de auto-colisiones (Self-Collisions), los grupos de planificación (Planning Groups), las poses de referencia (Robot Poses) y la integración con controladores, produciendo los archivos necesarios (como el SRDF, los YAML de configuración y los launch files) sin tener que escribirlos todos a mano desde cero.

### Configuración de MoveIt Setup Assistant

#### 1. Pantalla de inicio y carga del URDF

```bash
ros2 launch moveit_setup_assistant setup_assistant.launch.py 
```

En la pantalla inicial (**Start Screen**), haz clic en **Create New MoveIt Configuration Package**, selecciona el archivo URDF del brazo (`brazo_3gdl`) y pulsa **Load Files** para cargar la cadena cinemática y habilitar el resto de pestañas de configuración.

<p align="center">
  <img src="Pictures/moveit_paso1.png" width="360" alt="Pantalla inicial de MoveIt Setup Assistant">
  <img src="Pictures/moveit_paso1_2.png" width="360" alt="Carga del URDF en MoveIt Setup Assistant">
  <br>
  <em>Comparativa paso a paso en MoveIt Setup Assistant.</em>
</p>

<p align="center">
  <img src="Pictures/moveit_paso_1_3.png" width="550" alt="Modelo URDF cargado">
  <br>
  <em>Modelo URDF cargado en MoveIt</em>
</p>

#### 2. Matriz de Auto-Colisiones

En esta pestaña (**Self-Collisions**), MoveIt muestrea distintas posturas del robot para detectar qué pares de eslabones pueden excluirse de la comprobación de colisiones y así **acelerar la planificación de trayectorias** sin comprometer la seguridad.

* **Sampling Density (`10000`):** número de muestras aleatorias evaluadas para clasificar cada par de enlaces.
* **Min. collisions for "always"-colliding pairs (`95%`):** porcentaje mínimo de muestras en colisión para considerar que un par choca siempre.
* **Generate Collision Matrix:** calcula automáticamente la tabla de pares y marca como *Disabled* los que no requieren chequeo (por ejemplo, eslabones adyacentes como `link3` y `tool_mount_link`, o pares que nunca colisionan).

**Configuración recomendada:** pulsa **Generate Collision Matrix** manteniendo `10000` muestras y `95%`, revisa los pares activos marcando `show enabled pairs` para verificar que no se bloqueen posturas válidas ni se omitan choques reales, y continúa hacia **Virtual Joints** y **Planning Groups**.

<p align="center">
  <img src="Pictures/moveit_paso_2_1.png" width="360" alt="2_1">
  <img src="Pictures/moveit_paso_2_2.png" width="360" alt="2_2">
  <br>
  <em>Configuración y generación de la matriz de auto-colisiones en MoveIt Setup Assistant.</em>
</p>

**Qué significa cada elemento en la matriz:**

* **Casilla marcada con `✓`:** El chequeo de colisión entre esos dos eslabones está **desactivado** (MoveIt no avisará de colisión entre ellos).
* **Casilla vacía (como `base_link` ↔ `tool_mount_link`):** El chequeo de colisión está **activo** (MoveIt sí comprobará si el acople/bolígrafo llega a chocar con la base).
* **Colores de fondo en la tabla:**
  * **Azul claro:** Eslabones **adyacentes** en la cadena cinemática (`base_link`–`link1`, `link1`–`link2`, `link2`–`link3`, `link3`–`tool_mount_link`), desactivados por defecto al estar unidos por una articulación.
  * **Verde:** Pares que en las `51000` muestras **nunca entraron en colisión** (o cumplen la regla de exclusión del muestreo) y se desactivan para acelerar la planificación.
  * **Blanco / gris:** Pares activos (sin `✓`) o diagonales vacías del mismo enlace consigo mismo.

> **Nota sobre colisiones con el suelo o la mesa:** Esta matriz evalúa únicamente **auto-colisiones** entre eslabones del propio robot. El plano de trabajo o suelo se añade posteriormente como objeto de colisión dentro de la *Planning Scene* de MoveIt.

#### 3. Virtual Joints

En **Virtual Joints** definimos cómo se conecta la base del robot (`base_link`) con un marco de referencia externo (`world`) para establecer un sistema de coordenadas global estable y ubicar correctamente el entorno o los objetos de colisión en la *Planning Scene*.

* **Virtual Joint Name (`base_to_world`):** nombre de la unión virtual.
* **Child Link (`base_link`):** enlace base del brazo robótico.
* **Parent Frame Name (`world`):** marco de referencia global al que se ancla el sistema.
* **Type (`fixed`):** indica que la base permanece fija respecto a `world` (adecuado para un brazo estacionario o de sobremesa).

<p align="center">
  <img src="Pictures/moveit_paso_3_2.png" width="550" alt="Virtual joint base_to_world configurado en MoveIt Setup Assistant">
  <br>
  <em>Unión virtual.</em>
</p>

#### 4. Planning Groups

En **Planning Groups** definimos el grupo cinemático principal del brazo de 3 GDL que MoveIt utilizará para planificar trayectorias y comprobar colisiones:

* **Group Name:** `arm`.
* **Kinematic Solver:** `kdl_kinematics_plugin/KDLKinematicsPlugin` 
* **Group Default Planner:** `RRTConnect` 
* **Cadena cinemática (`Chain`):** `base_link -> tcp_link`, abarcando las articulaciones intermedios hasta la punta del bolígrafo (`tcp_link`).

<p align="center">
  <img src="Pictures/moveit_paso_4_1.png" width="360" alt="4_1">
  <img src="Pictures/moveit_paso_4_2.png" width="360" alt="4_2">
  <br>
  <em>Grupo <code>arm</code> registrado en <strong>Current Groups</strong> con la cadena <code>base_link -&gt; tcp_link</code>.</em>
</p>

#### 5. Robot Poses

En **Robot Poses** se almacenan configuraciones articulares predefinidas para el grupo `arm`, lo que permite mover el manipulador a posiciones de referencia sin depender de cinemática inversa:

* **`home`:** postura inicial erguida con las articulaciones en `0.0 rad`.

<p align="center">
  <img src="Pictures/moveit_paso_5_1.png" width="550" alt="Configuración de Robot Poses en MoveIt Setup Assistant">
  <br>
  <em>Definición de las posiciones de referencia.</em>
</p>

#### 6. ROS2 Control

En esta pestaña se añaden al modelo del robot las interfaces de `ros2_control` necesarias para que los controladores interactúen con cada articulación (`joint1`, `joint2` y `joint3`):

* **Command Interfaces (`position`):** define que el controlador enviará consignas de posición angular a cada articulación.
* **State Interfaces (`position`, `velocity`):** indica las variables de estado leídas de cada articulación, incluyendo el valor inicial (`initial_value`) tomado de las poses configuradas.
* **Bloque XML / `Add interfaces`:** genera las etiquetas `<joint>`, `<command_interface>` y `<state_interface>` que servirán como base para los controladores y la futura integración con el hardware.

<p align="center">
  <img src="Pictures/moveit_paso_6_1.png" width="550" alt="Configuración de interfaces ros2_control en MoveIt Setup Assistant">
  <br>
  <em>Interfaces de mando y estado de <code>ros2_control</code> configuradas para <code>joint1</code>, <code>joint2</code> y <code>joint3</code>.</em>
</p>

En **ROS 2 Controllers** se configura el controlador de `ros2_control` (por ejemplo, `JointTrajectoryController`) encargado de ejecutar sobre las articulaciones del grupo `arm` (`joint1`, `joint2` y `joint3`) las trayectorias generadas por MoveIt. De inicio emplea simulación por defecto, sirviendo como base para enlazar más adelante con el hardware. 

<p align="center">
  <img src="Pictures/moveit_paso_6_2.png" width="550" alt="6_2">
  <br>
  <em>Controlador de trayectoria configurado para el grupo <code>arm</code> en <code>ros2_control</code>.</em>
</p>

#### 7. MoveIt Controllers

En **MoveIt Controllers** se configura el controlador que MoveIt utiliza para ejecutar las trayectorias planificadas sobre el grupo `arm` (`joint1`, `joint2` y `joint3`) mediante la interfaz de acción `FollowJointTrajectory`:

* **Controller (`arm_controller`):** enlaza la planificación de MoveIt con el controlador correspondiente en `ros2_control` (tanto en simulación como en hardware).
* **Controller Type (`FollowJointTrajectory`):** estándar de MoveIt para enviar trayectorias articulares temporales a las articulaciones del brazo.
* **Joints (`joint1`, `joint2`, `joint3`):** articulaciones gestionadas por el controlador.

<p align="center">
  <img src="Pictures/moveit_paso_7_1.png" width="550" alt="Configuración de MoveIt Controllers en MoveIt Setup Assistant">
  <br>
  <em>Controlador <code>arm_controller</code> de tipo <code>FollowJointTrajectory</code> asignado a <code>joint1</code>, <code>joint2</code> y <code>joint3</code>.</em>
</p>

#### 8. Creación del Paquete.

<p align="center">
  <img src="Pictures/moveit_paso_8_1.png" width="360" alt="4_1">
  <img src="Pictures/moveit_paso_8_2.png" width="360" alt="4_2">
  <br>
  <em>Crear el paquete de ROS2 en la carpeta <code>ros2_ws/src/robotic_arm_moveit_config</code>.</em>
</p>

Tras generar el paquete en `ros2_ws/src/robotic_arm_moveit_config`, instala las dependencias de OMPL y MoveIt en ROS 2 Humble para evitar que `move_group` falle al cargar el planificador (`libompl.so.18`):

```bash
sudo apt update
sudo apt install --reinstall ros-humble-ompl ros-humble-moveit-planners-ompl ros-humble-moveit-ros-move-group
```

Finalmente compila el paquete y lanza la demo: 

```bash
colcon build --packages-select robotic_arm_moveit_config
ros2 launch robotic_arm_moveit_config demo.launch.py
```

<p align="center">
  <img src="Pictures/moveit_paso_8_3.png" width="550" alt="ok">
  <br>
  <em>Interfaz de RViz con los pluggins de MoveIt.</em>
</p>


---
## Autor
* **Autor:** Miguel Porcar Vicent.

