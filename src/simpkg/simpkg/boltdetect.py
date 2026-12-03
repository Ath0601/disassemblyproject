#!/usr/bin/env python3
"""
bolt_detector_node.py

ROS2 node that loads the trained YOLOv5s bolt/screw detector and runs
inference on camera images streamed from Ignition Gazebo (via ros_gz_bridge)
and visualizes results in RViz2.

Subscribes:
    /camera/image_raw      (sensor_msgs/Image)   -- raw camera feed from Gazebo

Publishes:
    /bolt_detector/detections     (vision_msgs/Detection2DArray) -- structured detections
    /bolt_detector/annotated_image (sensor_msgs/Image)           -- image with boxes drawn, for RViz2

Usage:
    ros2 run <your_package> bolt_detector_node.py \
        --ros-args -p weights_path:=/home/atharva/yolov5/runs/train/bolt-detector3/weights/best.pt \
                   -p image_topic:=/camera/image_raw \
                   -p conf_thres:=0.25 \
                   -p img_size:=960 \
                   -p device:=0

Notes:
    - This node assumes the YOLOv5 repo is on PYTHONPATH or installed, since it
      loads the model via torch.hub with source='local'. Adjust yolov5_repo_path
      if your ~/yolov5 clone lives elsewhere.
    - vision_msgs must be installed: `sudo apt install ros-<distro>-vision-msgs`
    - cv_bridge must be installed: `sudo apt install ros-<distro>-cv-bridge`
"""

import cv2
import torch
import numpy as np
import sys

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose
from cv_bridge import CvBridge


class BoltDetectorNode(Node):

    def __init__(self):
        super().__init__('bolt_detector_node')

        # ---- Parameters (override via --ros-args -p name:=value) ----
        self.declare_parameter('weights_path',
                                '/home/atharva/yolov5/runs/train/bolt-detector3/weights/best.pt')
        self.declare_parameter('yolov5_repo_path', '/home/atharva/yolov5')
        self.declare_parameter('image_topic', '/camera/color/image_raw')
        self.declare_parameter('conf_thres', 0.15)
        self.declare_parameter('iou_thres', 0.45)
        self.declare_parameter('img_size', 960)
        self.declare_parameter('device', '0')  # '0' for GPU, 'cpu' for CPU

        weights_path = self.get_parameter('weights_path').value
        repo_path = self.get_parameter('yolov5_repo_path').value
        image_topic = self.get_parameter('image_topic').value
        self.conf_thres = self.get_parameter('conf_thres').value
        self.iou_thres = self.get_parameter('iou_thres').value
        self.img_size = self.get_parameter('img_size').value
        device_param = self.get_parameter('device').value

        # ---- Load model ----
        self.get_logger().info(f'Loading YOLOv5 model from {weights_path} ...')
        self.device = torch.device(
            f'cuda:{device_param}' if device_param != 'cpu' and torch.cuda.is_available() else 'cpu'
        )

        sys.path.append(repo_path)
        from models.experimental import attempt_load
        from utils.general import non_max_suppression

        self.non_max_suppression = non_max_suppression
        self.model = attempt_load(weights_path, device=self.device)
        self.model.eval()
        self.get_logger().info(f'Model loaded on device: {self.device}')

        # ---- ROS interfaces ----
        self.bridge = CvBridge()

        self.image_sub = self.create_subscription(
            Image, image_topic, self.image_callback, qos_profile_sensor_data
        )

        self.detections_pub = self.create_publisher(
            Detection2DArray, '/bolt_detector/detections', 10
        )
        self.annotated_pub = self.create_publisher(
            Image, '/bolt_detector/annotated_image', 10
        )

        self.get_logger().info(f'Subscribed to {image_topic}, publishing detections + annotated image.')

    def image_callback(self, msg: Image):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().warn(f'Failed to convert image: {e}')
            return

        # Run inference using direct tensor pipeline (no torch.hub)
        h_orig, w_orig = frame.shape[:2]
        img_resized = cv2.resize(frame, (self.img_size, self.img_size))
        img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
        img_tensor = torch.from_numpy(img_rgb).to(self.device).permute(2, 0, 1).float() / 255.0
        img_tensor = img_tensor.unsqueeze(0)

        with torch.no_grad():
            pred = self.model(img_tensor)[0]
        pred = self.non_max_suppression(pred, conf_thres=self.conf_thres, iou_thres=self.iou_thres)[0]

        if pred is None or len(pred) == 0:
            self.detections_pub.publish(Detection2DArray())
            annotated_msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
            annotated_msg.header = msg.header
            self.annotated_pub.publish(annotated_msg)
            return

        # Scale boxes back to original image size
        scale_x, scale_y = w_orig / self.img_size, h_orig / self.img_size
        raw = pred.cpu().numpy()
        detections = raw.copy()
        detections[:, 0] *= scale_x  # x1
        detections[:, 2] *= scale_x  # x2
        detections[:, 1] *= scale_y  # y1
        detections[:, 3] *= scale_y  # y2

        # Build Detection2DArray message
        det_array = Detection2DArray()
        det_array.header = msg.header

        annotated = frame.copy()

        for x1, y1, x2, y2, conf, cls in detections:
            x1, y1, x2, y2 = map(float, (x1, y1, x2, y2))
            cls_id = int(cls)
            names = self.model.module.names if hasattr(self.model, 'module') else self.model.names
            label = names[cls_id] if names else str(cls_id)

            # Detection2D message
            det = Detection2D()
            det.header = msg.header
            det.bbox.center.position.x = (x1 + x2) / 2.0
            det.bbox.center.position.y = (y1 + y2) / 2.0
            det.bbox.size_x = x2 - x1
            det.bbox.size_y = y2 - y1

            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = label
            hyp.hypothesis.score = float(conf)
            det.results.append(hyp)

            det_array.detections.append(det)

            # Draw box + label for RViz2 visualization
            p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
            cv2.rectangle(annotated, p1, p2, (0, 255, 0), 2)
            cv2.putText(
                annotated, f'{label} {conf:.2f}', (p1[0], max(p1[1] - 5, 0)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA
            )

        self.detections_pub.publish(det_array)

        annotated_msg = self.bridge.cv2_to_imgmsg(annotated, encoding='bgr8')
        annotated_msg.header = msg.header
        self.annotated_pub.publish(annotated_msg)


def main(args=None):
    rclpy.init(args=args)
    node = BoltDetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()