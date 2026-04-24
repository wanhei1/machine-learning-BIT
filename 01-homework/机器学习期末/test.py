import gfootball.env as football_env

import numpy as np





# 定义行动选择函数

def choose_actions(obs, pheromones, alpha, beta):

    # 计算启发式信息矩阵

    heuristic_info = 1.0 / (obs[0][:11] + 1e-9)

    # 根据信息素浓度和启发式信息选择行动

    prob = pheromones * (heuristic_info ** alpha) * ((1.0 / heuristic_info) ** beta)

    prob /= prob.sum()

    action = np.random.choice(prob.shape[0], p=prob)

    return action





# 定义信息素更新函数

def update_pheromones(obs, actions, reward, pheromones, evaporation_rate, decay):

    rank = np.argsort(reward)[::-1]

    pheromones *= evaporation_rate

    for i in range(pheromones.shape[0]):

        if i == rank[0]:

            pheromones[i][obs[1]] += reward[i]

        if i == rank[1]:

            pheromones[i][obs[1]] += reward[i] * decay

        if i == rank[2]:

            pheromones[i][obs[1]] += reward[i] * decay * decay

        else:

            pheromones[i][obs[1]] += reward[i] * decay * decay * decay

    return pheromones





# 创建 Google Research Football 环境实例

env = football_env.create_environment(

    env_name='11_vs_11_easy_stochastic',

    stacked=False,

    logdir='/tmp/football',

    write_goal_dumps=False,

    write_full_episode_dumps=False,

    render=False,

    use_left_agent=True,

    left_players=2,

    representation='simple115',

    game_engine_episode_steps=4000,

    reward_experiment='scoring,checkpoints',

    show_prompts=False,

    blocking=False,

    write_video=False,

    dump_frequency=0)





# 初始化参数

num_iterations = 50

evaporation_rate = 0.5

alpha = 1.0

beta = 1.0

decay = 0.1

pheromones = np.ones((env.action_space.n, env.observation_space.shape[1]))



# 训练模型

obs = env.reset()

for i in range(10000):

    # 执行行动选择

    action = choose_actions(obs, pheromones, alpha, beta)

    # 将行动输入到环境中，获取下一个观测值、奖励和是否结束

    obs, reward, done, info = env.step(action)

    # 使用信息素更新

    pheromones = update_pheromones(obs, [action], [reward], pheromones, evaporation_rate, decay)

    # 如果环境已经结束，则重新开始

    if done:

        obs = env.reset()



# 关闭环境

env.close()

2.
def calcKernel(self):

        print('calcKernel')

        '''

        计算核函数

        使用的是高斯核 详见“7.3.3 常用核函数” 式7.90

        :return: 高斯核矩阵

        '''

        #初始化高斯核结果矩阵 大小 = 训练集长度m * 训练集长度m

        #k[i][j] = Xi * Xj

        k = [[0 for i in range(self.m)] for j in range(self.m)]



        #大循环遍历Xi，Xi为式7.90中的x

        for i in range(self.m):

            #每100个打印一次

            #不能每次都打印，会极大拖慢程序运行速度

            #因为print是比较慢的

            if i % 100 == 0:

                print('construct the kernel:', i, self.m)

            #得到式7.90中的X

            X = self.trainDataMat[i, :]

            #小循环遍历Xj，Xj为式7.90中的Z

            # 由于 Xi * Xj 等于 Xj * Xi，一次计算得到的结果可以

            # 同时放在k[i][j]和k[j][i]中，这样一个矩阵只需要计算一半即可

            #所以小循环直接从i开始

            for j in range(i, self.m):

                #获得Z

                Z = self.trainDataMat[j, :]

                #先计算||X - Z||^2

                result = (X - Z) * (X - Z).T

                #分子除以分母后去指数，得到的即为高斯核结果

                result = np.exp(-1 * result / (2 * self.sigma**2))

                #将Xi*Xj的结果存放入k[i][j]和k[j][i]中

                k[i][j] = result

                k[j][i] = result

        #返回高斯核矩阵

        return k