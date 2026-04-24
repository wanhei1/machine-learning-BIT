# https://github.com/sebastianheinz/stockprediction
# https://medium.com/mlreview/a-simple-deep-learning-model-for-stock-price-prediction-using-tensorflow-30505541d877

# select gpu
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '3'

# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
#%matplotlib inline
from sklearn.preprocessing import MinMaxScaler
import time

from tensorflow import keras
from tensorflow.keras.layers import Dense, LSTM
from tensorflow.keras.models import Sequential
from tensorflow.keras.losses import MSE
from tensorflow.keras.optimizers import Adam

###
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# read stacks data
data = pd.read_csv('data_stocks.csv')
data.describe()

data.info()

data.head()

print('begin', time.strftime('%Y-%m-%d', time.localtime(data['DATE'].min())))
print('end', time.strftime('%Y-%m-%d', time.localtime(data['DATE'].max())))

plt.plot(data['SP500'])

# train : test = 0.8 : 0.2
data.drop('DATE', axis=1, inplace=True)
data_train = data.iloc[:int(data.shape[0] * 0.8), :]
data_test = data.iloc[int(data.shape[0] * 0.8):, :]
print('training data shape:', data_train.shape)
print('test data shape', data_test.shape)

# scale data into the range for -1 to 1
scaler = MinMaxScaler(feature_range=(-1, 1))
scaler.fit(data_train)
data_train = scaler.transform(data_train)
data_test = scaler.transform(data_test)

X_train = data_train[:, 1:]
y_train = data_train[:, 0]
X_test = data_test[:, 1:]
y_test = data_test[:, 0]

# seq_len = 5
# X_train = np.array([data_train[i : i + seq_len, 0] for i in range(data_train.shape[0] - seq_len)]).squeeze()
# y_train = np.array([data_train[i + seq_len, 0] for i in range(data_train.shape[0] - seq_len)])
# X_test = np.array([data_test[i : i + seq_len, 0] for i in range(data_test.shape[0] - seq_len)]).squeeze()
# y_test = np.array([data_test[i + seq_len, 0] for i in range(data_test.shape[0] - seq_len)])

model = Sequential(layers=[
    Dense(1024, activation='relu', input_shape=X_train.shape[1:]),
    Dense(512, activation='relu'),
    Dense(256, activation='relu'),
    Dense(128, activation='relu'),
    Dense(1, activation='linear'),
])

model.summary()

model.compile(optimizer=Adam(lr=0.001), loss=MSE)

from tensorflow.keras.callbacks import LambdaCallback

def on_epoch_end(epoch, logs):
    y_pred = model.predict(X_test)
    plt.plot(y_test, label='test')
    plt.plot(y_pred, label='pred')
    plt.legend()
    plt.show()

model.fit(X_train, y_train,
          epochs=5,
          batch_size=256,
          shuffle=True,
          callbacks=[LambdaCallback(on_epoch_end=on_epoch_end)])

from tensorflow.keras.layers import Input, Dense, LSTM, InputLayer
from tensorflow.keras.models import Sequential

seq_len = 5
X_train = np.array([data_train[i : i + seq_len, 1:] for i in range(data_train.shape[0] - seq_len)])#[:, :, np.newaxis]
y_train = np.array([data_train[i + seq_len, 0] for i in range(data_train.shape[0] - seq_len)])
X_test = np.array([data_test[i : i + seq_len, 1:] for i in range(data_test.shape[0] - seq_len)]) #[:, :, np.newaxis]
y_test = np.array([data_test[i + seq_len, 0] for i in range(data_test.shape[0] - seq_len)])

X_train.shape

lstm_model = Sequential(layers=[
    InputLayer(input_shape=X_train.shape[1:]),
    LSTM(128),
    Dense(1, activation='linear'),
])

lstm_model.summary()

lstm_model.compile(loss=MSE, optimizer=Adam())

def on_epoch_end(epoch, logs):
    y_pred = lstm_model.predict(X_train)
    plt.plot(y_train, label='test')
    plt.plot(y_pred, label='pred')
    plt.legend()
    plt.show()

lstm_model.fit(X_train, y_train,
          epochs=5,
          batch_size=256,
          shuffle=True,
          callbacks=[LambdaCallback(on_epoch_end=on_epoch_end)]
              )

# 同步预测
y_pred_sync = model.predict(X_test)
y_pred_sync_reshaped = y_pred_sync.reshape(-1, 1)

# 反标准化同步预测结果
y_pred_sync_transformed = np.array(y_pred_sync_reshaped) * (scaler.data_max_[0] - scaler.data_min_[0]) + scaler.data_min_[0]
y_test_sync_transformed = y_test * (scaler.data_max_[0] - scaler.data_min_[0]) + scaler.data_min_[0]

# 可视化同步预测结果
plt.plot(y_test_sync_transformed, label='actual')
plt.plot(y_pred_sync_transformed, label='predicted')
plt.legend()
plt.title('同步预测')
plt.show()

# 异步预测
num_features = X_test.shape[2]
y_pred_async = []
max_predictions = 1000  # 设置最大预测次数
for i in range(len(X_test)):
    if i >= max_predictions:
        break
    X = np.expand_dims(X_test[i], axis=0)
    y_pred = lstm_model.predict(X)
    y_pred_async.append(y_pred[0, 0])

# 反标准化异步预测结果
y_pred_async_transformed = np.array(y_pred_async) * (scaler.data_max_[0] - scaler.data_min_[0]) + scaler.data_min_[0]
y_test_async_transformed = y_test[seq_len:seq_len+max_predictions] * (scaler.data_max_[0] - scaler.data_min_[0]) + scaler.data_min_[0]

# 可视化异步预测结果
plt.plot(y_test_async_transformed, label='actual')
plt.plot(y_pred_async_transformed, label='predicted')
plt.legend()
plt.title('异步预测')
plt.show()