#pragma once
#include <Arduino.h>
#include <micro_ros_platformio.h>
#include <rcl/rcl.h>
#include <rclc/executor.h>
#include <rclc/rclc.h>
#include <rmw_microros/rmw_microros.h>
#include <std_msgs/msg/string.h>
#include "link.h"

#define ROS_BAUD_RATE 115200
#define ROS_NODE_NAME "robot"
#define ROS_COMMAND_TOPIC "robot/command"
#define ROS_EVENT_TOPIC "robot/event"

#define ROS_QUEUE_LENGTH 16
#define ROS_MAX_COMMAND_LENGTH 32
#define ROS_TASK_STACK 10000
#define ROS_TASK_CORE 0  // loop() runs on core 1

#define ROS_CHECK_INTERVAL_MS 2000
#define ROS_PING_TIMEOUT_MS 100
#define ROS_PING_ATTEMPTS 3

// Talks to ROS 2 through the micro-ROS agent of the PC.
// It runs in its own task, so the robot keeps moving while there is no agent
class RosLink : public Link {

  public:
    void begin() override {
      esp_log_level_set("*", ESP_LOG_NONE);  // logs would mix with the messages
      Serial.begin(ROS_BAUD_RATE);
      set_microros_serial_transports(Serial);

      _commands = xQueueCreate(ROS_QUEUE_LENGTH, sizeof(char));
      _events = xQueueCreate(ROS_QUEUE_LENGTH, sizeof(const char*));
      xTaskCreatePinnedToCore(runTask, "ros", ROS_TASK_STACK, this, 1, nullptr, ROS_TASK_CORE);
    }

    bool receive(char& key) override {
      return xQueueReceive(_commands, &key, 0) == pdTRUE;
    }

    void send(const char* event) override { xQueueSend(_events, &event, 0); }

  private:
    QueueHandle_t _commands = nullptr;
    QueueHandle_t _events = nullptr;

    rcl_allocator_t _allocator;
    rclc_support_t _support;
    rcl_node_t _node;
    rcl_publisher_t _publisher;
    rcl_subscription_t _subscription;
    rclc_executor_t _executor;

    std_msgs__msg__String _command;
    char _command_text[ROS_MAX_COMMAND_LENGTH];

    static void runTask(void* link) { static_cast<RosLink*>(link)->run(); }

    void run() {
      while (true) {
        if (isAgentAvailable()) {
          if (connect()) exchangeMessages();
          disconnect();
        }
        delay(ROS_CHECK_INTERVAL_MS);
      }
    }

    bool isAgentAvailable() {
      return rmw_uros_ping_agent(ROS_PING_TIMEOUT_MS, ROS_PING_ATTEMPTS) == RMW_RET_OK;
    }

    // Returns when the agent is gone
    void exchangeMessages() {
      xQueueReset(_events);  // whatever happened without an agent is old news
      unsigned long last_check = millis();

      while (true) {
        rclc_executor_spin_some(&_executor, RCL_MS_TO_NS(10));
        publishEvents();
        delay(1);

        if (millis() - last_check < ROS_CHECK_INTERVAL_MS) continue;
        if (!isAgentAvailable()) return;
        last_check = millis();
      }
    }

    void publishEvents() {
      const char* text;
      while (xQueueReceive(_events, &text, 0) == pdTRUE) {
        std_msgs__msg__String event;
        event.data.data = const_cast<char*>(text);
        event.data.size = strlen(text);
        event.data.capacity = event.data.size + 1;
        (void)!rcl_publish(&_publisher, &event, nullptr);
      }
    }

    static void onCommand(const void* message, void* link) {
      const rosidl_runtime_c__String& text = static_cast<const std_msgs__msg__String*>(message)->data;
      for (size_t i = 0; i < text.size; i++) {
        xQueueSend(static_cast<RosLink*>(link)->_commands, &text.data[i], 0);
      }
    }

    bool connect() {
      _allocator = rcl_get_default_allocator();
      _support = {};
      _node = rcl_get_zero_initialized_node();
      _publisher = rcl_get_zero_initialized_publisher();
      _subscription = rcl_get_zero_initialized_subscription();
      _executor = rclc_executor_get_zero_initialized_executor();
      _command.data = {_command_text, 0, sizeof(_command_text)};

      const rosidl_message_type_support_t* text_type = ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String);

      return isOk(rclc_support_init(&_support, 0, nullptr, &_allocator))
        && isOk(rclc_node_init_default(&_node, ROS_NODE_NAME, "", &_support))
        && isOk(rclc_publisher_init_default(&_publisher, &_node, text_type, ROS_EVENT_TOPIC))
        && isOk(rclc_subscription_init_default(&_subscription, &_node, text_type, ROS_COMMAND_TOPIC))
        && isOk(rclc_executor_init(&_executor, &_support.context, 1, &_allocator))
        && isOk(rclc_executor_add_subscription_with_context(
             &_executor, &_subscription, &_command, onCommand, this, ON_NEW_DATA));
    }

    void disconnect() {
      rmw_context_t* context = rcl_context_get_rmw_context(&_support.context);
      if (context) rmw_uros_set_context_entity_destroy_session_timeout(context, 0);

      (void)!rclc_executor_fini(&_executor);
      (void)!rcl_subscription_fini(&_subscription, &_node);
      (void)!rcl_publisher_fini(&_publisher, &_node);
      (void)!rcl_node_fini(&_node);
      (void)!rclc_support_fini(&_support);
    }

    static bool isOk(rcl_ret_t result) { return result == RCL_RET_OK; }
};
