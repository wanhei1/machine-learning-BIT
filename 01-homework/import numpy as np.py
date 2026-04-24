import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix

# 随机生成一个混淆矩阵数据
labels = np.random.randint(low=0, high=5, size=100)
predictions = np.random.randint(low=0, high=5, size=100)

# 计算混淆矩阵
cm = confusion_matrix(labels, predictions)

# 绘制混淆矩阵图
plt.figure(figsize=(10, 8))
sns.heatmap(cm, annot=True, cmap='Blues')
plt.xlabel('Predicted labels')
plt.ylabel('True labels')
plt.title('Confusion Matrix')
plt.show()