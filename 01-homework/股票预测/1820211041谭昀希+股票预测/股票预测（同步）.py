import mindspore.nn as nn
import numpy as np
import pandas as pd
from mindspore import Tensor
from mindspore import context, Model
from mindspore.train.callback import LossMonitor
from sklearn.preprocessing import MinMaxScaler
from mindspore import dataset as ds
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

# 为目标股票价格使用新的缩放器
scaler_target = MinMaxScaler(feature_range=(-1, 1))
# 假设目标股票价格是数据的第一列
scaler_target.fit(data_train[:, :1])

X_train = Tensor(data_train[:, 1:].astype('float32'))
y_train = Tensor(data_train[:, 0].astype('float32'))
X_test = Tensor(data_test[:, 1:].astype('float32'))
y_test = Tensor(data_test[:, 0].astype('float32'))

input_dim = X_train.shape[1]
hidden_1 = 2048
hidden_2 = 1024
hidden_3 = 512
hidden_4 = 256
epochs = 60
batch_size = 128
lr = 0.001
output_dim = 1

context.set_context(mode=context.GRAPH_MODE, device_target="CPU")

class Net(nn.Cell):
    def __init__(self):
        super(Net, self).__init__()
        self.fc1 = nn.Dense(input_dim, hidden_1, weight_init='normal')
        self.fc2 = nn.Dense(hidden_1, hidden_2, weight_init='normal')
        self.fc3 = nn.Dense(hidden_2, hidden_3, weight_init='normal')
        self.fc4 = nn.Dense(hidden_3, hidden_4, weight_init='normal')
        self.fc5 = nn.Dense(hidden_4, output_dim, weight_init='normal')
        self.relu = nn.ReLU()

    def construct(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        x = self.relu(x)
        x = self.fc3(x)
        x = self.relu(x)
        x = self.fc4(x)
        x = self.relu(x)
        x = self.fc5(x)
        return x

class Loss(nn.Cell):
    def __init__(self):
        super(Loss, self).__init__()
        self.loss = nn.loss.MSELoss()

    def construct(self, pred, label):
        return self.loss(pred, label)

net = Net()
opt = nn.optim.Adam(net.trainable_params(), learning_rate=lr)
loss = Loss()
model = Model(net, loss_fn=loss, optimizer=opt, metrics=None)

def generator_func():
    for i in range(X_train.shape[0]):
        yield (X_train[i], y_train[i])

train_dataset = ds.GeneratorDataset(source=generator_func, column_names=["data", "label"])
train_dataset = train_dataset.batch(batch_size)

model.train(epochs, train_dataset, callbacks=[LossMonitor()], dataset_sink_mode=False)

def test_generator_func():
    for i in range(X_test.shape[0]):
        yield (X_test[i], y_test[i])

test_dataset = ds.GeneratorDataset(source=test_generator_func, column_names=["data", "label"])
test_dataset = test_dataset.batch(batch_size)

# 预测训练数据并计算训练数据的均方误差（MSE）
train_predictions = []
for i in range(X_train.shape[0]):
    pred = model.predict(Tensor(X_train[i].reshape(1, -1)))
    train_predictions.append(pred.asnumpy().item())
train_predictions = scaler_target.inverse_transform(np.array(train_predictions).reshape(-1, 1))
y_train_orig = scaler_target.inverse_transform(y_train.reshape(-1, 1))
mse_train = np.mean((y_train_orig - train_predictions) ** 2)
print(f"MSE on train data: {mse_train}")

# 预测测试数据并计算测试数据的均方误差（MSE）
test_predictions = []
for i in range(X_test.shape[0]):
    pred = model.predict(Tensor(X_test[i].reshape(1, -1)))
    test_predictions.append(pred.asnumpy().item())
test_predictions = scaler_target.inverse_transform(np.array(test_predictions).reshape(-1, 1))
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
plt.savefig('stock_price_prediction_同步.png')

plt.show()
