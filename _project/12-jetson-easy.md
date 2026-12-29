---
date: 2021-02-14 # Estimated from site history (see #7)
title: "jetson-easy"
excerpt: ":nut_and_bolt: Automatically script to setup and configure your NVIDIA Jetson [Nano, Xavier, TX2i, TX2, TX1, TK1] . This script run different modules to update, fix and patch the kernel, install ROS and other..."
permalink: /project/jetson-easy/
classes: wide
number: 2017
link: https://github.com/rbonghi/jetson_easy
header:
  og_image_alt: "Illustration of a fairy godmother waving a wand over a Jetson board"
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/project/jetson-easy/jetson-easy_header.png
  teaser: /assets/project/jetson-easy/jeson-easy.jpg
  actions:
    - label: "Github"
      url: "https://github.com/rbonghi/jetson_easy"
---

The idea of this project is automatically update and setup your [NVIDIA Jetson](https://developer.nvidia.com/embedded-computing) [Nano, Xavier, TX2i, TX2, TX1, TK1] embedded board without wait a lot of time.

Main features:
* [**Biddibi Boddibi Boo**]({{ page.link }}#biddibi-boddibi-boo) is an automatic and **REMOTE** NVIDIA Jetson installer, from update&upgrade, patch the kernel or install [ROS](https://www.ros.org/)
* The [**Jetson_performance**]({{ page.link }}#jetson_performance-jetson_variables-and-jetson_release) is a service to control the performance of the board, [**jetson_variables**]({{ page.link }}#jetson_performance-jetson_variables-and-jetson_release) add new environments variables and [**jetson_release**]({{ page.link }}#jetson_performance-jetson_variables-and-jetson_release) show the information about the board.

If you want start with this toolkit you can write in your server bash:
```console
ubuntu@server:~$ git clone https://github.com/rbonghi/jetson_easy.git
ubuntu@server:~$ cd jetson_easy
ubuntu@server:~/jetson_easy$ ./biddibi_boddibi_boo.sh
```

[Jetson Easy on GitHub]({{ page.link }})