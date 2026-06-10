#include <ros/ros.h>
#include <geometry_msgs/Twist.h>
#include <boost/asio.hpp>
#include <boost/bind.hpp>
#include <string>
#include <thread>
#include <atomic>
#include <mutex>
#include <cstring>
#include <stdio.h>

extern "C" {
#include "./rosport/usb_process.h"
extern void SaveToBuff(uint8_t* src,uint32_t len);

ROS_DiffCar_t my_ROS_DiffCar;
ROS_Odometry_t my_ROS_Odometry;
extern uint8_t updateROSvalue; 
}

boost::asio::io_service io;
boost::asio::serial_port serial(io);
std::mutex serial_mutex;  
ros::Publisher twist_pub;

ROS_DiffCar_t current_cmd = {0.0, 0.0}; 
ros::Time last_cmd_time;                    
std::mutex cmd_mutex;            
double cmd_timeout_sec = 0.2;                 

void onSerialData(const boost::system::error_code& error, size_t bytes_transferred) {
    if (!error) {
        static uint8_t buffer[1024];
        size_t len = serial.read_some(boost::asio::buffer(buffer, sizeof(buffer)));
        if (len > 0) {
            SaveToBuff(buffer, len);
        }
        serial.async_read_some(boost::asio::buffer(buffer, sizeof(buffer)),
                               boost::bind(onSerialData, boost::asio::placeholders::error,
                                           boost::asio::placeholders::bytes_transferred));
    } else {
        ROS_ERROR("Serial read error: %s", error.message().c_str());
    }
}

bool sendDataFrame(const uint8_t* frame, uint16_t len) {
    std::lock_guard<std::mutex> lock(serial_mutex);
    try {
        boost::asio::write(serial, boost::asio::buffer(frame, len));
        return true;
    } catch (boost::system::system_error& e) {
        ROS_ERROR("Serial write error: %s", e.what());
        return false;
    }
}

void sendCommand(const ROS_DiffCar_t& cmd) {
    DataPacket_Header header;
    header.switchChannel = usbdata_Self;
    header.cmd_or_data = CMD_SET_MASTER(usbdata_ymtech_diffCar);
    header.packLen = sizeof(ROS_DiffCar_t);

    uint16_t frameLen = 0;
    uint8_t* frame = packData_staticBuffer(&header, (uint8_t*)&cmd, &frameLen);
    if (frame) {
        if (sendDataFrame(frame, frameLen)) {
            ROS_DEBUG("Sent cmd: linear=%.3f, angular=%.3f", cmd.linear_x, cmd.angular_z);
        }
    } else {
        ROS_WARN("Failed to pack data");
    }
}

void timerCallback(const ros::TimerEvent&) {
    bool timeout = false;
    ROS_DiffCar_t cmd_to_send;

    {
        std::lock_guard<std::mutex> lock(cmd_mutex);
        // if ((ros::Time::now() - last_cmd_time).toSec() > cmd_timeout_sec) {
        //     current_cmd.linear_x = 0.0;
        //     current_cmd.angular_z = 0.0;
        //     timeout = true;
        // }
        cmd_to_send = current_cmd;
    }

    if (timeout) {
        ROS_DEBUG("Cmd timeout, sending zero");
    }
    sendCommand(cmd_to_send);
}

void cmdVelCallback(const geometry_msgs::Twist::ConstPtr& msg) {
    std::lock_guard<std::mutex> lock(cmd_mutex);
    current_cmd.linear_x = msg->linear.x;
    current_cmd.angular_z = msg->angular.z;
    last_cmd_time = ros::Time::now();
    ROS_DEBUG("Received new cmd: linear=%.3f, angular=%.3f", current_cmd.linear_x, current_cmd.angular_z);
}

int main(int argc, char** argv) {
    ros::init(argc, argv, "usb_to_ros");
    ros::NodeHandle nh("~");

    std::string port;
    int baudrate;
    nh.param<std::string>("port", port, "/dev/ttyACM0");
    nh.param<int>("baudrate", baudrate, 115200);
    nh.param<double>("cmd_timeout", cmd_timeout_sec, 0.2);

    try {
        serial.open(port);
        serial.set_option(boost::asio::serial_port_base::baud_rate(baudrate));
        serial.set_option(boost::asio::serial_port_base::character_size(8));
        serial.set_option(boost::asio::serial_port_base::stop_bits(boost::asio::serial_port_base::stop_bits::one));
        serial.set_option(boost::asio::serial_port_base::parity(boost::asio::serial_port_base::parity::none));
        ROS_INFO("Serial port %s opened at %d baud", port.c_str(), baudrate);
    } catch (boost::system::system_error& e) {
        ROS_FATAL("Failed to open serial port: %s", e.what());
        return 1;
    }

    static uint8_t read_buf[1024];
    serial.async_read_some(boost::asio::buffer(read_buf, sizeof(read_buf)),
                           boost::bind(onSerialData, boost::asio::placeholders::error,
                                       boost::asio::placeholders::bytes_transferred));

    twist_pub = nh.advertise<geometry_msgs::Twist>("/cmd_vel_from_device", 10);
    ros::Subscriber cmd_sub = nh.subscribe("/cmd_vel", 10, cmdVelCallback);

    ros::Timer timer = nh.createTimer(ros::Duration(0.03), timerCallback);

    std::thread io_thread([&]() { io.run(); });

    last_cmd_time = ros::Time::now(); 

    ros::Rate rate(50); 
    while (ros::ok()) {
        USB_ProcessData_Pre();
        USB_ProcessData_Switch();

        if(updateROSvalue)
        {
            updateROSvalue = 0;
            geometry_msgs::Twist twist;
            twist.linear.x = my_ROS_Odometry.linear_x;
            twist.angular.z = my_ROS_Odometry.angular_z;
            twist_pub.publish(twist);
            ROS_DEBUG("Published twist from device: linear=%.3f, angular=%.3f",
                      twist.linear.x, twist.angular.z);
        }

        ros::spinOnce();
        rate.sleep();
    }

    io.stop();
    io_thread.join();
    serial.close();
    return 0;
}
