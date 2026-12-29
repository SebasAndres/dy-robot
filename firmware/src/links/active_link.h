#pragma once

// The environment of platformio.ini chooses the link
#ifdef USE_ROS
  #include "ros_link.h"
  typedef RosLink ActiveLink;
#else
  #include "serial_link.h"
  typedef SerialLink ActiveLink;
#endif
