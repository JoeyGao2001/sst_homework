# -*- coding: utf-8 -*-
"""
课堂作业题目1：东海月平均海表温度空间分布图
数据：NOAA OISST v2.1，2011年5月
"""

# 第一步：导入需要用到的工具库
import xarray as xr                # 处理 .nc 数据
import matplotlib.pyplot as plt    # 画图
import cartopy.crs as ccrs         # 地图投影
import cartopy.feature as cfeature # 地图上的海岸线、陆地等
import glob                        # 用来查找文件夹里的文件
import os                          # 操作系统路径操作

# 第二步：设置数据所在文件夹路径
# 假设所有 .nc 文件都放在当前文件夹下的 'data' 子文件夹里，
# 或者直接放在和这个 .py 文件同一个文件夹里。
# 为了方便，我们直接把 .nc 文件放在和本代码相同的文件夹下。
data_folder = "."   # "." 表示当前文件夹

# 第三步：查找所有 .nc 文件（2011年5月的文件）
file_pattern = os.path.join(data_folder, "oisst-avhrr-v02r01.201105*.nc")
file_list = sorted(glob.glob(file_pattern))

print(f"找到 {len(file_list)} 个数据文件：")
for f in file_list:
    print(f"  {os.path.basename(f)}")

if len(file_list) == 0:
    raise FileNotFoundError("没有找到任何 .nc 文件，请检查文件是否放在正确位置。")

# 第四步：读取所有文件并合并成一个数据集
# open_mfdataset 可以一次读取多个文件，并自动按时间维度拼接
ds = xr.open_mfdataset(file_list, combine='by_coords')

# 看看数据集里有什么变量（这一步只是检查，可省略）
print("\n数据集概况：")
print(ds)

# 第五步：提取海表温度变量 'sst'
# 原始数据里有一个多余的维度 'zlev'，我们用 squeeze 把它去掉
sst = ds['sst'].squeeze(drop=True)
# sst 现在是一个三维数组：时间(time) × 纬度(lat) × 经度(lon)

# 第六步：裁剪出东海区域
# 东海大致范围：经度 117°E ~ 130°E，纬度 22°N ~ 33°N
lon_min, lon_max = 117, 130
lat_min, lat_max = 22, 33

# 使用 sel 方法选取范围内的数据，注意经纬度顺序
sst_region = sst.sel(lat=slice(lat_min, lat_max), lon=slice(lon_min, lon_max))

# 第七步：计算月平均（沿着时间维度求平均）
sst_month_mean = sst_region.mean(dim='time', keep_attrs=True)

# 第八步：开始画图
# 创建一个画布，并指定使用等经纬度投影（最普通的地图投影）
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

# 添加地图要素：陆地、海岸线、国界线
ax.add_feature(cfeature.LAND, facecolor='lightgray', edgecolor='black')
ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=0.5)

# 绘制海表温度填色图
# pcolormesh 会根据经纬度和温度值填充颜色
pcm = ax.pcolormesh(sst_month_mean.lon, sst_month_mean.lat, sst_month_mean,
                    cmap='Spectral_r',           # 颜色方案，_r表示倒转色条（红色为高温）
                    transform=ccrs.PlateCarree(),
                    vmin=15, vmax=30)             # 固定颜色范围，使不同月份可比较

# 添加颜色条
cbar = plt.colorbar(pcm, ax=ax, orientation='horizontal',
                    pad=0.05, shrink=0.8, label='Sea Surface Temperature (°C)')

# 添加经纬度网格线
gl = ax.gridlines(draw_labels=True, dms=True, x_inline=False, y_inline=False,
                  linewidth=0.5, color='gray', alpha=0.5)
gl.top_labels = False      # 顶部不显示经度标签
gl.right_labels = False    # 右侧不显示纬度标签

# 设置标题
ax.set_title('Monthly Mean SST in East China Sea (May 2011)', fontsize=14)

# 第九步：保存图片到文件
output_file = 'SST_EastChinaSea_201105.png'
plt.savefig(output_file, dpi=200, bbox_inches='tight')
print(f"\n图片已保存为: {output_file}")

# 第十步：显示图片（如果在支持交互的环境下）
plt.show()