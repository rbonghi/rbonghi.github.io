---
date: 2021-12-22 # Estimated from site history (see #7)
title: "Drone"
excerpt: "This concept drone use an Infineon Larix 5 board."
permalink: /robot/drone
toc: true
toc_label: "Table of Contents"
toc_icon: "cog"
toc_sticky: true
header:
  og_image_alt: "Quadcopter with protective rings around its four propellers"
  overlay_color: "#000"
  overlay_filter: "0.5"
  teaser: /assets/robot/drone/NewDrone-protection.jpg
  overlay_image: /assets/robot/drone/NewDrone-protection.jpg
concept:
  - url: /assets/robot/drone/NewDroneBase.jpg
    image_path: /assets/robot/drone/NewDroneBase.jpg
    alt: "Drone base"
    title: "Drone base"
  - url: /assets/robot/drone/NewDrone-feet.jpg
    image_path: /assets/robot/drone/NewDrone-feet.jpg
    alt: "Drone concept - feet"
    title: "Drone concept - feet"
  - url: /assets/robot/drone/NewDrone-protection.jpg
    image_path: /assets/robot/drone/NewDrone-protection.jpg
    alt: "Drone concept with protections"
    title: "Drone concept with protections"
controller:
  - url: /assets/robot/drone/XMC4500.jpg
    image_path: /assets/robot/drone/XMC4500.jpg
    alt: "Infineon XMC4500"
    title: "Infineon XMC4500"
  - url: /assets/robot/drone/IMU.jpg
    image_path: /assets/robot/drone/IMU.jpg
    alt: "Infineon XMC4500 - IMU"
    title: "Infineon XMC4500 - IMU"
  - url: /assets/robot/drone/motor_control.jpg
    image_path: /assets/robot/drone/motor_control.jpg
    alt: "Infineon XMC4500 - motor control"
    title: "Infineon XMC4500 - motor control"
components:
  - url: /assets/robot/drone/motors_parts.jpg
    image_path: /assets/robot/drone/motors_parts.jpg
    alt: "drone components"
    title: "drone components"
  - url: /assets/robot/drone/battery.jpg
    image_path: /assets/robot/drone/battery.jpg
    alt: "LiPo Battery"
    title: "LiPo Battery"
  - url: /assets/robot/drone/brushless.jpg
    image_path: /assets/robot/drone/brushless.jpg
    alt: "Brushless motors"
    title: "Brushless motors"
  - url: /assets/robot/drone/propeller.jpg
    image_path: /assets/robot/drone/propeller.jpg
    alt: "Propellers"
    title: "Propellers"
---

The Infineon Larix 5 use an open source IMU using standard interfaces/connectors to work with any commercial Engine Speed Control (ESC) and Radio Control (RC). All software is used for academic education in several universities and hosted from [MCI Innsbruck](https://www.mci.edu/en/).

All code is available also on [github](https://github.com/ManagementCenterInnsbruck/InfineonMulticopter_LARIX).

## Concept

{% include gallery id="concept" caption="Drone concept" %}

## Drone control

{% include gallery id="controller" caption="Infineon XMC4500" %}

## Components

{% include gallery id="components" caption="Drone components" layout="half" %}
