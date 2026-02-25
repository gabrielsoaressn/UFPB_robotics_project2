#!/usr/bin/env python3
"""
Script para enviar um goal de navegação para o Nav2

Este script envia uma pose de destino para o action server NavigateToPose
do Nav2 e monitora o progresso da navegação.

Uso:
    python3 send_nav_goal.py

Ou adicione permissão de execução:
    chmod +x send_nav_goal.py
    ./send_nav_goal.py
"""

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
from action_msgs.msg import GoalStatus


class NavGoalSender(Node):
    """Nó ROS 2 para enviar goals de navegação"""

    def __init__(self):
        super().__init__('nav_goal_sender')

        # Action client para NavigateToPose
        self._action_client = ActionClient(
            self,
            NavigateToPose,
            'navigate_to_pose'
        )

        self.get_logger().info('Aguardando action server NavigateToPose...')
        self._action_client.wait_for_server()
        self.get_logger().info('Action server encontrado!')

    def send_goal(self, x, y, theta_z=0.0, theta_w=1.0):
        """
        Envia um goal de navegação

        Args:
            x (float): Posição X no frame 'map' (metros)
            y (float): Posição Y no frame 'map' (metros)
            theta_z (float): Componente Z da orientação quaternion
            theta_w (float): Componente W da orientação quaternion
        """
        # Criar mensagem de goal
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = PoseStamped()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()

        # Definir posição
        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.position.z = 0.0

        # Definir orientação (quaternion)
        goal_msg.pose.pose.orientation.x = 0.0
        goal_msg.pose.pose.orientation.y = 0.0
        goal_msg.pose.pose.orientation.z = theta_z
        goal_msg.pose.pose.orientation.w = theta_w

        self.get_logger().info(f'Enviando goal: x={x}, y={y}, theta_z={theta_z}, theta_w={theta_w}')

        # Enviar goal com callbacks
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """Callback quando o servidor aceita ou rejeita o goal"""
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Goal rejeitado pelo servidor!')
            return

        self.get_logger().info('Goal aceito! Navegando...')

        # Aguardar resultado
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        """Callback para receber feedback durante a navegação"""
        feedback = feedback_msg.feedback

        # Calcular distância restante
        current_pose = feedback.current_pose.pose
        distance_remaining = feedback.distance_remaining

        self.get_logger().info(
            f'Posição atual: x={current_pose.position.x:.2f}, y={current_pose.position.y:.2f} | '
            f'Distância restante: {distance_remaining:.2f}m'
        )

    def get_result_callback(self, future):
        """Callback quando a navegação é concluída"""
        result = future.result().result
        status = future.result().status

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('✓ Goal alcançado com sucesso!')
        elif status == GoalStatus.STATUS_ABORTED:
            self.get_logger().error('✗ Navegação abortada!')
        elif status == GoalStatus.STATUS_CANCELED:
            self.get_logger().warn('⚠ Navegação cancelada!')
        else:
            self.get_logger().info(f'Navegação finalizada com status: {status}')

        # Shutdown após conclusão
        rclpy.shutdown()


def main(args=None):
    """Função principal"""
    rclpy.init(args=args)

    # Criar nó
    nav_goal_sender = NavGoalSender()

    # Exemplo: enviar goal para posição (2.0, 1.0) com orientação padrão
    # Você pode modificar esses valores conforme necessário
    target_x = 2.0
    target_y = 1.0
    target_theta_z = 0.0
    target_theta_w = 1.0

    print("\n" + "="*60)
    print("   ENVIANDO GOAL DE NAVEGAÇÃO")
    print("="*60)
    print(f"   Destino: x={target_x}m, y={target_y}m")
    print(f"   Frame: map")
    print("="*60 + "\n")

    # Enviar goal
    nav_goal_sender.send_goal(target_x, target_y, target_theta_z, target_theta_w)

    # Spin para processar callbacks
    try:
        rclpy.spin(nav_goal_sender)
    except KeyboardInterrupt:
        nav_goal_sender.get_logger().info('Interrompido pelo usuário')
    finally:
        nav_goal_sender.destroy_node()


if __name__ == '__main__':
    main()
