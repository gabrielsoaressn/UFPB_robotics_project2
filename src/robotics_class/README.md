# Robotics Class - Nav2 Navigation Package

Pacote ROS 2 para prática de navegação autônoma usando Nav2 com Behavior Tree customizada.

## 📦 Estrutura do Pacote

```
robotics_class/
├── behavior_trees/
│   └── my_nav_to_pose_bt.xml       # Behavior Tree customizada para NavigateToPose
├── launch/
│   └── navigation_launch.py         # Launcher principal do Nav2
├── params/
│   └── nav2_params.yaml             # Parâmetros de configuração do Nav2
├── CMakeLists.txt
├── package.xml
└── README.md
```

## 🚀 Como Usar

### 1. Build do Workspace

```bash
cd ~/Projects/UFPB_robotics_project2
colcon build --symlink-install
source install/setup.bash
```

### 2. Iniciar o Simulador (exemplo com TurtleBot3)

```bash
# Exportar modelo do robô
export TURTLEBOT3_MODEL=burger

# Iniciar Gazebo
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### 3. Iniciar o Sistema de Navegação

Em outro terminal:

```bash
source install/setup.bash
ros2 launch robotics_class navigation_launch.py
```

### 4. Definir Pose Inicial (opcional, se usar AMCL)

```bash
# Via RViz: Use a ferramenta "2D Pose Estimate"
# Ou via comando:
ros2 topic pub --once /initialpose geometry_msgs/PoseWithCovarianceStamped '{
  header: {frame_id: "map"},
  pose: {
    pose: {position: {x: 0.0, y: 0.0, z: 0.0}, orientation: {w: 1.0}}
  }
}'
```

### 5. Enviar Goal de Navegação

#### Opção A: Via RViz
1. Abra o RViz2
2. Use a ferramenta "Nav2 Goal" ou "2D Goal Pose"
3. Clique no mapa para definir a pose de destino

#### Opção B: Via comando (CLI)

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose '{
  pose: {
    header: {frame_id: "map"},
    pose: {
      position: {x: 2.0, y: 1.0, z: 0.0},
      orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
    }
  }
}'
```

#### Opção C: Via Python Script

Crie um arquivo `send_nav_goal.py`:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped

def main():
    rclpy.init()
    node = rclpy.create_node('nav_goal_sender')

    action_client = ActionClient(node, NavigateToPose, 'navigate_to_pose')
    action_client.wait_for_server()

    goal_msg = NavigateToPose.Goal()
    goal_msg.pose = PoseStamped()
    goal_msg.pose.header.frame_id = 'map'
    goal_msg.pose.pose.position.x = 2.0
    goal_msg.pose.pose.position.y = 1.0
    goal_msg.pose.pose.orientation.w = 1.0

    node.get_logger().info('Enviando goal...')
    send_goal_future = action_client.send_goal_async(goal_msg)

    rclpy.spin_until_future_complete(node, send_goal_future)
    node.get_logger().info('Goal enviado!')

    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Execute:
```bash
python3 send_nav_goal.py
```

## 🌳 Behavior Tree Customizada

A Behavior Tree `my_nav_to_pose_bt.xml` implementa a seguinte lógica:

1. **Navegação Principal** (PipelineSequence):
   - **ComputePathToPose**: Planeja o caminho até o goal
     - Recuperação: Limpa costmap global se falhar
   - **GoalReached**: Verifica se já chegou
   - **FollowPath**: Segue o caminho planejado
     - Recuperação: Limpa costmap local se falhar

2. **Recuperações** (executadas em RoundRobin quando falha):
   - Limpar costmap local
   - Limpar costmap global
   - Girar 90° (1.57 rad)
   - Recuar 30cm
   - Limpar ambos costmaps
   - Girar 360° (3.14 rad)

## ⚙️ Parâmetros Principais

Editáveis em `params/nav2_params.yaml`:

### Controller (DWB)
- `max_vel_x: 0.26` - Velocidade linear máxima (m/s)
- `max_vel_theta: 1.0` - Velocidade angular máxima (rad/s)
- `xy_goal_tolerance: 0.25` - Tolerância de posição (m)
- `yaw_goal_tolerance: 0.25` - Tolerância de orientação (rad)

### Costmaps
- `robot_radius: 0.22` - Raio do robô (m)
- `inflation_radius: 0.55` - Raio de inflação de obstáculos (m)
- Local costmap: 3x3m, rolante
- Global costmap: estático com obstáculos

### Planner
- Plugin: NavfnPlanner (Dijkstra)
- `tolerance: 0.5` - Tolerância do planejador

## 🔍 Debugging

### Visualizar Behavior Tree
```bash
ros2 run nav2_bt_navigator bt_logger
```

### Monitorar tópicos
```bash
# Ver caminho planejado
ros2 topic echo /plan

# Ver comandos de velocidade
ros2 topic echo /cmd_vel

# Ver status da navegação
ros2 action list
ros2 action info /navigate_to_pose
```

### Logs
```bash
ros2 run rqt_console rqt_console
```

## 📚 Referências

- [Nav2 Documentation](https://navigation.ros.org/)
- [Behavior Trees in Nav2](https://navigation.ros.org/behavior_trees/index.html)
- [Nav2 Configuration Guide](https://navigation.ros.org/configuration/index.html)
- [ROS 2 Documentation](https://docs.ros.org/)

## 🐛 Troubleshooting

### Erro: "Failed to find plugin"
- Verifique se todas as dependências do Nav2 estão instaladas
- Rode: `sudo apt install ros-<distro>-nav2-*`

### Robô não se move
- Verifique se os costmaps estão sendo publicados
- Verifique se há transformações entre map, odom e base_link
- Confirme que o Lifecycle Manager iniciou todos os nós

### Navegação falha constantemente
- Ajuste os parâmetros do controller (velocidades, tolerâncias)
- Ajuste o raio de inflação dos costmaps
- Verifique a qualidade do mapa e localização

## 📝 Licença

MIT License
