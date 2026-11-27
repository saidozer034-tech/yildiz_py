# yildiz_py

ROS 2 `turtlesim` kullanarak `(3.0, 3.0)` konumundan `0°` açıyla başlayıp 5 köşeli yıldız çizen Python paketi.

## Derleme
    cd ~/ros2_ws
    colcon build --packages-select yildiz_py
    source install/setup.bash

## Çalıştırma
1. Turtlesim düğümünü başlatın:
    ros2 run turtlesim turtlesim_node

2. Yıldız çizim düğümünü çalıştırın (varsayılan `kenar = 4.0`):
    ros2 run yildiz_py yildiz_dugumu

3. Farklı kenar uzunluğu parametresi ile çalıştırmak için:
    ros2 run yildiz_py yildiz_dugumu --ros-args -p kenar:=3.0
