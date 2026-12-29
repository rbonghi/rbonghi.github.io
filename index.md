---
layout: splash
title: "Robotics, Software & Product Design"
excerpt: "Raffaello Bonghi's robots, open-source software for NVIDIA Jetson and 3D-printed accessories for kitesurfing and CrossFit."
tagline: "I'm Raffaello Bonghi, a robotics engineer who loves building things, from autonomous robots to kitesurfing gear."
header:
  og_image_alt: "Raffaello Bonghi at Maker Faire Rome with the exhibition floor behind him"
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/posts/MFR/2018/01-MFR2018.jpg
  actions:
  - label: ":sparkling_heart: Sponsor"
    url: "https://github.com/sponsors/rbonghi"
  - label: "About me"
    url: "/raffaello-bonghi"
  - label: "Contact"
    url: "/contact"
intro:
  - excerpt: |-
      👋 **Ciao, I'm Raffaello!**

      I grew up in Rome 🛵 and now live in Manchester, England. I was building [robots](/robot/) long before I studied automation and robotics at [Sapienza University of Rome and Université Paris-Sud](/raffaello-bonghi).

      When I'm not working on my [open-source projects](/project/), you'll often find me kitesurfing or training at the CrossFit gym. Sometimes a day on the water sends me straight back to the 3D printer to make [something for my kiteboard](/sport/).

      I write about my projects here, including the bits that didn't go to plan.
feature_row:
  - image_path: https://nanosaur.ai/assets/images/intro.jpg
    alt: "nanosaur"
    title: "🦕 nanosaur"
    excerpt: "The smallest NVIDIA Jetson dinosaur robot, fully 3D printable, open-source, ROS2 & Isaac ROS based."
    url: "https://nanosaur.ai/"
    btn_label: "Make it"
    btn_class: "btn--success"
  - image_path: /assets/images/panther-card.jpg
    alt: "Panther"
    title: "🐆 Panther"
    excerpt: "Panther an autonomous tracked robot, with a ZED2 stereocamera and an NVIDIA Jetson AGX Xavier."
    url: "https://rpanther.github.io/"
    btn_label: "Read More"
    btn_class: "btn--success"
  - image_path: https://github.com/rbonghi/jetson_stats/raw/master/docs/images/jtop.gif
    alt: "jetson-stats"
    title: "📊 jetson-stats"
    excerpt: "Simple package for monitoring and control your NVIDIA Jetson [Orin, Xavier, Nano, TX] series"
    url: "jetson_stats"
    btn_label: "Install"
    btn_class: "btn--success"
footer: 
  - excerpt: 'I am proudly part of :pizza: [pizzarobotics](https://pizzarobotics.org) community'
---

{% include feature_row id="intro" type="center" %}

{% include feature_row %}

{% include feature_row id="footer" type="center" %}

{% include latest_posts %}
