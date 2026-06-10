/******************************************************************************************************************************
 *                                __  __            __  ____     ______          __                                            
 *                                \ \/ /___ _____  /  |/  (_)   /_  __/__  _____/ /_                                           
 *                                 \  / __ `/ __ \/ /|_/ / /_____/ / / _ \/ ___/ __ \                                          
 *                                 / / /_/ / /_/ / /  / / /_____/ / /  __/ /__/ / / /                                          
 *                                /_/\__,_/\____/_/  /_/_/     /_/  \___/\___/_/ /_/                                           
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  B站     : (妖米猫人) https://space.bilibili.com/314022084                                                                   
 *  淘宝    : www.yaomi-tech.taobao.com                                                                                        
 *  官网    : www.yaomi-tech.com                                                                                               
 *  ========================================================================================================================== 
 *  文件    : mini_laser_node.c                                                                                                
 *  作者    : 妖米科技团队 (ymtech Team)                                                                                         
 *  版本    : V1.0                                                                                                             
 *  日期    : 2025-12-16                                                                                                       
 *  概要    : 妖米科技Mini-V1雷达驱动 - ROS接口发布节点                                                                        
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  设计要点:                                                                                                                  
 * 1. STM32单片机雷达程序移植到ROS， 适配LaserScan，支持RVIZ显示。                                                                                                              
 *                                                                                                                             
 *  ========================================================================================================================== 
 *  版权声明: (c) 2025 妖米科技团队 - 保留所有权利                                                                                  
 *****************************************************************************************************************************/
#include <ros/ros.h>
#include <sensor_msgs/LaserScan.h>
#include <tf/transform_broadcaster.h>
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>
#include <string.h>
#include <thread>
#include <mutex>
#include "mini_laser_driver/ymtech_mini_laser.h"


class miniLaserDriver {
private:
    ros::NodeHandle nh_;
    ros::Publisher laser_pub_;
    tf::TransformBroadcaster tf_broadcaster_;
    
    int serial_fd_;
    std::string port_;
    int baudrate_;
    
    std::thread read_thread_;
    bool running_;
    std::mutex data_mutex_;
    
    // ROS参数
    std::string frame_id_;
    double angle_min_;
    double angle_max_;
    double angle_increment_;
    double range_min_;
    double range_max_;
    double scan_time_;
    bool inverted_;
    
public:
    miniLaserDriver() : 
        running_(false),
        serial_fd_(-1),
        port_("/dev/ttyUSB0"),
        frame_id_("laser"),
        angle_min_(-M_PI),
        angle_max_(M_PI),
        angle_increment_(M_PI/180.0),  
        range_min_(0.05),
        range_max_(12.0),
        scan_time_(0.1),
        inverted_(false)
    {
        // 获取参数
        ros::NodeHandle private_nh("~");
        private_nh.param("port", port_, port_);
        private_nh.param("frame_id", frame_id_, frame_id_);
        private_nh.param("angle_min", angle_min_, angle_min_);
        private_nh.param("angle_max", angle_max_, angle_max_);
        private_nh.param("range_min", range_min_, range_min_);
        private_nh.param("range_max", range_max_, range_max_);
        private_nh.param("inverted", inverted_, inverted_);
        
        // 创建发布器
        laser_pub_ = nh_.advertise<sensor_msgs::LaserScan>("scan", 10);
        
        // 打开串口
        if (!openSerial()) {
            ROS_ERROR("Failed to open serial port: %s", port_.c_str());
            return;
        }
        
        // 初始化雷达驱动
        initLaser();
        
        // 启动读取线程
        running_ = true;
        read_thread_ = std::thread(&miniLaserDriver::readSerialThread, this);
        
        ROS_INFO("mini Laser Driver started on port: %s", port_.c_str());
    }
    
    ~miniLaserDriver() {
        running_ = false;
        if (read_thread_.joinable()) {
            read_thread_.join();
        }
        ymtech_mini_StopScan();
        close(serial_fd_);
    }
    
private:
    bool openSerial() {
        serial_fd_ = open(port_.c_str(), O_RDWR | O_NOCTTY | O_NONBLOCK);
        if (serial_fd_ < 0) {
            ROS_ERROR("Failed to open port %s: %s", port_.c_str(), strerror(errno));
            return false;
        }
        
        // 配置串口
        struct termios tty;
        memset(&tty, 0, sizeof(tty));
        
        if (tcgetattr(serial_fd_, &tty) != 0) {
            ROS_ERROR("Error getting termios attributes: %s", strerror(errno));
            close(serial_fd_);
            return false;
        }
        
        // 设置波特率
        speed_t speed = B115200;
        
        cfsetospeed(&tty, speed);
        cfsetispeed(&tty, speed);
        
        // 8N1
        tty.c_cflag &= ~PARENB;
        tty.c_cflag &= ~CSTOPB;
        tty.c_cflag &= ~CSIZE;
        tty.c_cflag |= CS8;
        tty.c_cflag &= ~CRTSCTS;
        tty.c_cflag |= CREAD | CLOCAL;
        
        tty.c_lflag &= ~ICANON;
        tty.c_lflag &= ~ECHO;
        tty.c_lflag &= ~ECHOE;
        tty.c_lflag &= ~ECHONL;
        tty.c_lflag &= ~ISIG;
        
        tty.c_iflag &= ~(IXON | IXOFF | IXANY);
        tty.c_iflag &= ~(IGNBRK | BRKINT | PARMRK | ISTRIP | INLCR | IGNCR | ICRNL);
        
        tty.c_oflag &= ~OPOST;
        tty.c_oflag &= ~ONLCR;
        
        tty.c_cc[VTIME] = 10;    // 等待数据的超时时间（0.1秒）
        tty.c_cc[VMIN] = 0;      // 最小读取字节数
        
        if (tcsetattr(serial_fd_, TCSANOW, &tty) != 0) {
            ROS_ERROR("Error setting termios attributes: %s", strerror(errno));
            close(serial_fd_);
            return false;
        }
        
        ROS_INFO("Opened serial port %s at %d baud", port_.c_str(), 115200);
        return true;
    }
    
    void initLaser() {
        // 初始化雷达驱动
        ymtech_mini_Init(&serial_fd_);
        
        // 开始扫描
        if (ymtech_mini_StartScan()) {
            ROS_INFO("Laser scan started successfully");
        } else {
            ROS_ERROR("Failed to start laser scan");
        }

        // 等待初始化完成
        // usleep(500000);  // 500ms
        
    }
    
    void readSerialThread() {
        uint8_t buffer[256];
        
        while (running_ && ros::ok()) {
            int bytes_read = read(serial_fd_, buffer, sizeof(buffer));
            
            if (bytes_read > 0) {
                for (int i = 0; i < bytes_read; i++) {
                    mini_ros_uart_receive_data(buffer[i]);
                    ymtech_mini_ctrl.mode = YMTECH_mini_MODE_DATA;
                    ymtech_mini_UART_RxCpltCallback(&serial_fd_);
                }
            } else if (bytes_read < 0) {
                if (errno != EAGAIN && errno != EWOULDBLOCK) {
                    ROS_ERROR("Serial read error: %s", strerror(errno));
                    break;
                }
            }
            
            if (ymtech_mini_IsDataReady()) {
                publishScan();
            }
            
            usleep(1000);  // 1ms 延迟
        }
    }
    
    void publishScan() {
        std::lock_guard<std::mutex> lock(data_mutex_);
        
        // 创建LaserScan消息
        sensor_msgs::LaserScan scan_msg;
        
        scan_msg.header.stamp = ros::Time::now();
        scan_msg.header.frame_id = frame_id_;
        
        scan_msg.angle_min = angle_min_;
        scan_msg.angle_max = angle_max_;
        scan_msg.angle_increment = angle_increment_;
        scan_msg.time_increment = 0.0;  // 根据实际扫描时间设置
        scan_msg.scan_time = scan_time_;
        scan_msg.range_min = range_min_;
        scan_msg.range_max = range_max_;
        
        // 填充距离数据
        scan_msg.ranges.resize(360);
        scan_msg.intensities.resize(360);
        
        for (int i = 0; i < 360; i++) {
            uint16_t raw_distance = ymtech_mini_GetDistance(i);
            uint8_t intensity = ymtech_mini_GetIntensity(i);
            float distance_m = raw_distance / 1000.0f;
            if (raw_distance == 0 || distance_m < range_min_ || distance_m > range_max_) {
                scan_msg.ranges[i] = std::numeric_limits<float>::infinity();
            } else {
                scan_msg.ranges[i] = distance_m;
            }
            
            scan_msg.intensities[i] = intensity;
        }
        
        // 如果雷达倒置，反转角度顺序
        if (inverted_) {
            std::vector<float> temp_ranges = scan_msg.ranges;
            std::vector<float> temp_intensities = scan_msg.intensities;
            
            for (int i = 0; i < 360; i++) {
                int idx = 359 - i;
                scan_msg.ranges[idx] = temp_ranges[i];
                scan_msg.intensities[idx] = temp_intensities[i];
            }
        }
        
        laser_pub_.publish(scan_msg);
        publishTransform();
    }
    
    void publishTransform() {
        tf::Transform transform;
        transform.setOrigin(tf::Vector3(0.0, 0.0, 0.0));
        tf::Quaternion q;
        q.setRPY(0, 0, 0);
        transform.setRotation(q);
        
        tf_broadcaster_.sendTransform(
            tf::StampedTransform(
                transform,
                ros::Time::now(),
                "base_link",
                frame_id_
            )
        );
    }
};

int main(int argc, char** argv) {
    ros::init(argc, argv, "mini_laser_driver");
    
    miniLaserDriver driver;
    
    ros::spin();
    
    return 0;
}