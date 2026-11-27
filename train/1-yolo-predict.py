#!/usr/bin/env python
# coding: utf-8

# In[ ]:


## 使用yolo12进行预测


# In[1]:


import os
from ultralytics import YOLO

# 以脚本所在目录为基准目录，避免依赖运行时工作目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = YOLO('yolo12n.pt')
# 使用model进行目标检测
results = model(os.path.join(BASE_DIR, "000000000139.jpg"))
results[0].show()


# In[2]:


# 在验证集上评估
metrics = model.val(data=os.path.join(BASE_DIR, "coco.yaml"), save_json=True)
print(metrics.box.map)  # 打印mAP指标
