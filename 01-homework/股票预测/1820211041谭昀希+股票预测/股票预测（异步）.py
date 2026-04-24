import mindspore.nn as nn
import numpy as np
import pandas as pd
from mindspore import Tensor, context, Model
from sklearn.preprocessing import MinMaxScaler
from mindspore.train.callback import LossMonitor
from mindspore import dataset as ds
from mindspore.common.initializer import Normal
import matplotlib.pyplot as plt

# 读取数据集
data = pd.read_csv('data_stocks.csv')
data.drop('DATE', axis=1, inplace=True)
data_train = data.iloc[:int(data.shape[0] * 0.8), :]
data_test = data.iloc[int(data.shape[0] * 0.8):, :]

# 数据归一化
scaler = MinMaxScaler(feature_range=(-1, 1))
scaler.fit(data_train)
data_train = scaler.transform(data_train)
data_test = scaler.transform(data_test)

# 为目标股票价格使用一个新的缩放器
scaler_target = MinMaxScaler(feature_range=(-1, 1))
# 假设目标股票价格是数据的第一列
scaler_target.fit(data_train[:, :1])

# 定义参数和超参数
seq_len = 5
hidden_size = 128
output_dim = 1
batch_size = 256
epochs = 20
learning_rate = 0.0001

# 准备训练和测试数据
X_train = np.array([data_train[i : i + seq_len, :5] for i in range(data_train.shape[0] - seq_len)]).astype('float32')
y_train = np.array([data_train[i + seq_len, 0] for i in range(data_train.shape[0] - seq_len)]).astype('float32')
X_test = np.array([data_test[i : i + seq_len, :5] for i in range(data_test.shape[0] - seq_len)]).astype('float32')
y_test = np.array([data_test[i + seq_len, 0] for i in range(data_test.shape[0] - seq_len)]).astype('float32')

X_train = Tensor(X_train)
y_train = Tensor(y_train)
X_test = Tensor(X_test)
y_test = Tensor(y_test)

# 设置运行模式和设备目标
context.set_context(mode=context.GRAPH_MODE, device_target="CPU")

# 定义LSTM模型
class LSTM(nn.Cell):
    def __init__(self):
        super(LSTM, self).__init__()
        self.lstm = nn.LSTM(input_size=5, hidden_size=hidden_size, has_bias=True, bidirectional=False)
        self.fc = nn.Dense(hidden_size, output_dim, weight_init=Normal(0.02))
        self.relu = nn.ReLU()

    def construct(self, x):
        x, _ = self.lstm(x)
        x = x[:, -1, :]  # 选择最后一个时间步的输出
        x = self.fc(x)
        x = self.relu(x)
        return x

# 定义损失函数
class Loss(nn.Cell):
    def __init__(self):
        super(Loss, self).__init__()
        self.loss = nn.loss.MSELoss()

    def construct(self, pred, label):
        return self.loss(pred, label)

# 创建训练数据集
def generator_func():
    for i in range(X_train.shape[0]):
        yield (X_train[i], y_train[i])

train_dataset = ds.GeneratorDataset(source=generator_func, column_names=["data", "label"])
train_dataset = train_dataset.batch(batch_size)

# 训练模型
net = LSTM()
loss = Loss()
opt = nn.optim.Adam(net.trainable_params(), learning_rate=learning_rate)
model = Model(net, loss_fn=loss, optimizer=opt, metrics=None)
model.train(epochs, train_dataset, callbacks=[LossMonitor()], dataset_sink_mode=False)

# 创建测试数据集
def test_generator_func():
    for i in range(X_test.shape[0]):
        yield (X_test[i], y_test[i])

test_dataset = ds.GeneratorDataset(source=test_generator_func, column_names=["data", "label"])
test_dataset = test_dataset.batch(batch_size)

# 异步预测并计算均方误差（MSE）
train_predictions = model.predict(Tensor(X_train))
train_predictions = scaler_target.inverse_transform(train_predictions.asnumpy().reshape(-1, 1))
y_train_orig = scaler_target.inverse_transform(y_train.reshape(-1, 1))
mse_train = np.mean((y_train_orig - train_predictions) ** 2)
print(f"MSE on train data: {mse_train}")

test_predictions = model.predict(Tensor(X_test))
test_predictions = scaler_target.inverse_transform(test_predictions.asnumpy().reshape(-1, 1))
y_test_orig = scaler_target.inverse_transform(y_test.reshape(-1, 1))
mse_test = np.mean((y_test_orig - test_predictions) ** 2)
print(f"MSE on test data: {mse_test}")

# 绘制原始价格和预测价格的图表
df_result = pd.DataFrame({"original": y_test_orig.ravel(), "predicted": test_predictions.ravel()})
plt.figure(figsize=(14, 8))
plt.plot(df_result["original"], label="Original Price")
plt.plot(df_result["predicted"], label="Predicted Price")
plt.title("Stock Price Prediction")
plt.xlabel("Time")
plt.ylabel("Stock Price")
plt.legend()
# 保存图像
plt.savefig('stock_price_prediction_异步.png')

plt.show()
