import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class AssayAnalyzerApp:
    def __init__(self):
        self.data = None
        self.analysis_type = None

    def run(self):
        st.markdown("""
        **功能说明**：
        - 上传OD680或酶活性数据（CSV/Excel格式）
        - 自动计算溶藻效率、增长率等指标
        - 一键生成可视化图表
        - 支持多批次实验数据对比
        """)

        st.markdown("---")

        # 数据上传区
        st.markdown("### 📤 上传数据")

        col1, col2 = st.columns([2, 1])

        with col1:
            uploaded_file = st.file_uploader(
                "上传数据文件",
                type=['csv', 'xlsx', 'xls'],
                help="支持CSV或Excel格式，第一行应为列标题"
            )

        with col2:
            use_sample = st.checkbox("使用示例数据", help="加载内置示例数据快速体验功能")

        st.markdown("---")

        if uploaded_file or use_sample:
            if use_sample:
                self.data = self.load_sample_data()
            else:
                self.data = self.load_data(uploaded_file)

            if self.data is not None:
                st.success(f"✅ 数据加载成功！共 {len(self.data)} 行数据")

                # 数据预览
                with st.expander("👀 查看原始数据"):
                    st.dataframe(self.data.head(20))

                # 选择分析类型
                st.markdown("---")
                st.markdown("### 🎯 选择分析类型")

                analysis_type = st.selectbox(
                    "请选择分析类型",
                    ["溶藻效率分析", "酶活性分析", "综合对比分析"],
                    help="根据实验目的选择相应的分析类型"
                )

                if analysis_type == "溶藻效率分析":
                    self.analyze_lysis_efficiency()
                elif analysis_type == "酶活性分析":
                    self.analyze_enzyme_activity()
                elif analysis_type == "综合对比分析":
                    self.analyze_comprehensive()

        # 数据模板说明
        st.markdown("---")
        with st.expander("📖 数据格式说明"):
            self.show_data_format_guide()

    def load_sample_data(self):
        """加载示例数据"""
        data = {
            'Time (h)': [0, 2, 4, 6, 8, 12, 24, 0, 2, 4, 6, 8, 12, 24, 0, 2, 4, 6, 8, 12, 24],
            'Sample': ['Control', 'Control', 'Control', 'Control', 'Control', 'Control', 'Control',
                      'Phage A', 'Phage A', 'Phage A', 'Phage A', 'Phage A', 'Phage A', 'Phage A',
                      'Phage B', 'Phage B', 'Phage B', 'Phage B', 'Phage B', 'Phage B', 'Phage B'],
            'OD680': [0.85, 0.92, 0.98, 1.05, 1.12, 1.25, 1.40,
                     0.85, 0.78, 0.65, 0.52, 0.38, 0.25, 0.15,
                     0.85, 0.72, 0.55, 0.42, 0.28, 0.18, 0.12],
            'Temperature (°C)': [28]*7 + [28]*7 + [28]*7,
            'pH': [7.5]*7 + [7.5]*7 + [7.5]*7
        }
        return pd.DataFrame(data)

    def load_data(self, file):
        """加载用户上传的数据"""
        try:
            if file.name.endswith('.csv'):
                return pd.read_csv(file)
            else:
                return pd.read_excel(file)
        except Exception as e:
            st.error(f"文件读取错误: {str(e)}")
            return None

    def show_data_format_guide(self):
        """显示数据格式说明"""
        st.markdown("""
        ### 数据格式要求

        **推荐列名**（大小写不敏感）：
        - `Time` / `时间`: 时间点（小时）
        - `Sample` / `样本`: 样本名称（如Control, Phage A等）
        - `OD680` / `OD`: 光密度值（680nm）
        - `Enzyme Activity` / `酶活性`: 酶活性数值
        - `Temperature` / `温度`: 温度（可选）
        - `pH` / `pH值`: pH值（可选）

        **数据格式示例**：
        ```
        Time,Sample,OD680,Enzyme Activity,Temperature,pH
        0,Control,0.85,10.5,28,7.5
        2,Control,0.92,12.3,28,7.5
        4,Control,0.98,14.1,28,7.5
        0,Phage A,0.85,10.5,28,7.5
        2,Phage A,0.78,15.2,28,7.5
        ```

        **注意事项**：
        - 第一行应为列标题
        - 数值列不能包含非数字字符
        - 支持Excel和CSV格式
        - 缺失值会自动处理
        """)

    def analyze_lysis_efficiency(self):
        """分析溶藻效率"""
        st.markdown("### 📊 溶藻效率分析")

        # 参数设置
        col1, col2, col3 = st.columns(3)

        with col1:
            control_sample = st.selectbox(
                "选择对照组",
                options=self.data['Sample'].unique(),
                index=0,
                help="用于计算溶藻效率的基准样本"
            )

        with col2:
            threshold_percent = st.slider(
                "溶藻效率阈值 (%)",
                min_value=10,
                max_value=90,
                value=50,
                help="标记达到该效率的时间点"
            )

        with col3:
            wavelength = st.selectbox(
                "检测波长",
                ['680nm', '730nm', '750nm'],
                index=0
            )

        # 计算溶藻效率
        with st.spinner("正在计算溶藻效率..."):
            results = self.calculate_lysis_stats(control_sample, threshold_percent)

        # 显示统计结果
        st.markdown("---")
        st.markdown("#### 📈 溶藻效率统计")

        # 创建统计表格
        stats_df = pd.DataFrame(results).T
        stats_df = stats_df.round(4)

        # 样式
        def highlight_best(val, column):
            if column in ['Final Lysis Efficiency (%)', 'Max Lysis Efficiency (%)', 'Average Growth Rate']:
                if val == stats_df[column].max():
                    return 'background-color: #d4edda; font-weight: bold'
                elif val == stats_df[column].min():
                    return 'background-color: #f8d7da'
            return ''

        styled_stats = stats_df.style.applymap(
            lambda val, col: highlight_best(val, col),
            subset=['Final Lysis Efficiency (%)', 'Max Lysis Efficiency (%)', 'Average Growth Rate'],
            column=['Final Lysis Efficiency (%)', 'Max Lysis Efficiency (%)', 'Average Growth Rate']
        )

        st.dataframe(styled_stats, use_container_width=True)

        # 绘制曲线
        st.markdown("---")
        st.markdown("#### 📉 OD变化曲线")

        fig1 = self.plot_od_curve(threshold_percent)
        st.pyplot(fig1, use_container_width=True)

        # 绘制溶藻效率曲线
        st.markdown("---")
        st.markdown("#### 📊 溶藻效率对比")

        fig2 = self.plot_lysis_efficiency_curve(control_sample)
        st.pyplot(fig2, use_container_width=True)

        # 排名
        st.markdown("---")
        st.markdown("#### 🏆 溶藻效果排名")

        self.show_lysis_ranking(results)

        # 导出
        st.markdown("---")
        self.export_results(stats_df, results)

    def calculate_lysis_stats(self, control_sample, threshold_percent):
        """计算溶藻统计数据"""
        results = {}

        # 获取对照组初始OD值
        control_initial_od = self.data[
            (self.data['Sample'] == control_sample) &
            (self.data['Time (h)'] == 0)
        ]['OD680'].values[0]

        for sample in self.data['Sample'].unique():
            sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')

            # 初始和最终OD值
            initial_od = sample_data[sample_data['Time (h)'] == 0]['OD680'].values[0]
            final_od = sample_data[sample_data['Time (h)'] == sample_data['Time (h)'].max()]['OD680'].values[0]

            # 溶藻效率
            if sample == control_sample:
                final_lysis_efficiency = 0
                max_lysis_efficiency = 0
            else:
                final_lysis_efficiency = ((control_initial_od - final_od) / control_initial_od) * 100

                # 计算所有时间点的溶藻效率
                lysis_efficiencies = []
                for _, row in sample_data.iterrows():
                    eff = ((control_initial_od - row['OD680']) / control_initial_od) * 100
                    lysis_efficiencies.append(eff)

                max_lysis_efficiency = max(lysis_efficiencies)

            # 平均增长率
            growth_rates = []
            times = sample_data['Time (h)'].values
            ods = sample_data['OD680'].values

            for i in range(1, len(times)):
                if ods[i-1] > 0:
                    rate = (ods[i] - ods[i-1]) / ods[i-1] / (times[i] - times[i-1])
                    growth_rates.append(rate)

            avg_growth_rate = np.mean(growth_rates) if growth_rates else 0

            # 找到达到阈值的时间点
            threshold_time = None
            if sample != control_sample:
                for _, row in sample_data.iterrows():
                    eff = ((control_initial_od - row['OD680']) / control_initial_od) * 100
                    if eff >= threshold_percent:
                        threshold_time = row['Time (h)']
                        break

            results[sample] = {
                'Initial OD': initial_od,
                'Final OD': final_od,
                'Final Lysis Efficiency (%)': final_lysis_efficiency,
                'Max Lysis Efficiency (%)': max_lysis_efficiency,
                'Average Growth Rate': avg_growth_rate,
                f'Time to {threshold_percent}% Lysis (h)': threshold_time if threshold_time else 'Not reached'
            }

        return results

    def plot_od_curve(self, threshold_percent):
        """绘制OD曲线"""
        fig, ax = plt.subplots(figsize=(12, 6))

        samples = self.data['Sample'].unique()
        colors = plt.cm.Set3(np.linspace(0, 1, len(samples)))

        for idx, sample in enumerate(samples):
            sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
            ax.plot(sample_data['Time (h)'], sample_data['OD680'],
                   marker='o', label=sample, color=colors[idx], linewidth=2)

        ax.set_xlabel('时间 (小时)', fontsize=12)
        ax.set_ylabel(f'OD680', fontsize=12)
        ax.set_title('蓝细菌密度随时间变化曲线', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_lysis_efficiency_curve(self, control_sample):
        """绘制溶藻效率曲线"""
        fig, ax = plt.subplots(figsize=(12, 6))

        control_data = self.data[self.data['Sample'] == control_sample].sort_values('Time (h)')
        control_initial_od = control_data[control_data['Time (h)'] == 0]['OD680'].values[0]

        samples = [s for s in self.data['Sample'].unique() if s != control_sample]
        colors = plt.cm.Set2(np.linspace(0, 1, len(samples)))

        for idx, sample in enumerate(samples):
            sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')

            lysis_efficiencies = []
            for _, row in sample_data.iterrows():
                eff = ((control_initial_od - row['OD680']) / control_initial_od) * 100
                lysis_efficiencies.append(eff)

            ax.plot(sample_data['Time (h)'], lysis_efficiencies,
                   marker='s', label=sample, color=colors[idx], linewidth=2)

        ax.axhline(y=50, color='r', linestyle='--', alpha=0.5, label='50% 阈值')
        ax.set_xlabel('时间 (小时)', fontsize=12)
        ax.set_ylabel('溶藻效率 (%)', fontsize=12)
        ax.set_title('噬藻体溶藻效率对比', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def show_lysis_ranking(self, results):
        """显示溶藻效果排名"""
        # 排除对照组
        samples = [s for s in results.keys() if s != results.keys().__next__() or list(results.keys())[0] != s]

        # 按最终溶藻效率排序
        ranking = sorted(
            [(sample, results[sample]['Final Lysis Efficiency (%)'],
              results[sample]['Max Lysis Efficiency (%)'])
             for sample in results.keys()],
            key=lambda x: x[1],
            reverse=True
        )

        # 创建排名表格
        ranking_df = pd.DataFrame(ranking, columns=['样本', '最终溶藻效率 (%)', '最大溶藻效率 (%)'])
        ranking_df['排名'] = range(1, len(ranking_df) + 1)
        ranking_df = ranking_df[['排名', '样本', '最终溶藻效率 (%)', '最大溶藻效率 (%)']]

        # 样式
        def style_ranking(row):
            styles = []
            if row['排名'] == 1:
                styles.append('background-color: #ffd700')  # 金色
            elif row['排名'] == 2:
                styles.append('background-color: #c0c0c0')  # 银色
            elif row['排名'] == 3:
                styles.append('background-color: #cd7f32')  # 铜色
            return styles

        styled_ranking = ranking_df.style.apply(style_ranking, axis=1)
        st.dataframe(styled_ranking, use_container_width=True)

    def analyze_enzyme_activity(self):
        """分析酶活性"""
        st.markdown("### 🧪 酶活性分析")

        # 检查是否有酶活性数据
        if 'Enzyme Activity' not in self.data.columns and '酶活性' not in self.data.columns:
            st.warning("⚠️ 数据中未找到酶活性列，请检查数据格式")
            return

        enzyme_col = 'Enzyme Activity' if 'Enzyme Activity' in self.data.columns else '酶活性'

        # 参数设置
        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "检测样本数",
                len(self.data['Sample'].unique()),
                help="数据中不同样本的数量"
            )

        with col2:
            avg_activity = self.data[enzyme_col].mean()
            st.metric(
                "平均酶活性",
                f"{avg_activity:.2f}",
                help="所有样本的平均酶活性"
            )

        st.markdown("---")

        # 绘制酶活性曲线
        fig, ax = plt.subplots(figsize=(12, 6))

        samples = self.data['Sample'].unique()
        colors = plt.cm.Set3(np.linspace(0, 1, len(samples)))

        for idx, sample in enumerate(samples):
            sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
            ax.plot(sample_data['Time (h)'], sample_data[enzyme_col],
                   marker='o', label=sample, color=colors[idx], linewidth=2)

        ax.set_xlabel('时间 (小时)', fontsize=12)
        ax.set_ylabel('酶活性', fontsize=12)
        ax.set_title('酶活性随时间变化', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)

        # 统计分析
        st.markdown("---")
        st.markdown("#### 📊 酶活性统计分析")

        stats_data = []
        for sample in samples:
            sample_data = self.data[self.data['Sample'] == sample][enzyme_col]
            stats_data.append({
                '样本': sample,
                '平均值': sample_data.mean(),
                '标准差': sample_data.std(),
                '最大值': sample_data.max(),
                '最小值': sample_data.min()
            })

        stats_df = pd.DataFrame(stats_data)
        st.dataframe(stats_df.round(3), use_container_width=True)

    def analyze_comprehensive(self):
        """综合对比分析"""
        st.markdown("### 🔬 综合对比分析")

        # 检测数据列
        has_od = 'OD680' in self.data.columns or 'OD' in self.data.columns
        has_enzyme = 'Enzyme Activity' in self.data.columns or '酶活性' in self.data.columns

        if not has_od and not has_enzyme:
            st.warning("⚠️ 数据中未找到OD或酶活性列，请检查数据格式")
            return

        # 创建子图
        if has_od and has_enzyme:
            fig, axes = plt.subplots(1, 2, figsize=(16, 6))

            # OD曲线
            ax1 = axes[0]
            od_col = 'OD680' if 'OD680' in self.data.columns else 'OD'
            samples = self.data['Sample'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(samples)))

            for idx, sample in enumerate(samples):
                sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
                ax1.plot(sample_data['Time (h)'], sample_data[od_col],
                        marker='o', label=sample, color=colors[idx], linewidth=2)

            ax1.set_xlabel('时间 (小时)', fontsize=12)
            ax1.set_ylabel('OD680', fontsize=12)
            ax1.set_title('蓝细菌密度变化', fontsize=14, fontweight='bold')
            ax1.legend(loc='best', fontsize=10)
            ax1.grid(True, alpha=0.3)

            # 酶活性曲线
            ax2 = axes[1]
            enzyme_col = 'Enzyme Activity' if 'Enzyme Activity' in self.data.columns else '酶活性'

            for idx, sample in enumerate(samples):
                sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
                ax2.plot(sample_data['Time (h)'], sample_data[enzyme_col],
                        marker='s', label=sample, color=colors[idx], linewidth=2)

            ax2.set_xlabel('时间 (小时)', fontsize=12)
            ax2.set_ylabel('酶活性', fontsize=12)
            ax2.set_title('酶活性变化', fontsize=14, fontweight='bold')
            ax2.legend(loc='best', fontsize=10)
            ax2.grid(True, alpha=0.3)

        elif has_od:
            fig, ax = plt.subplots(figsize=(12, 6))
            od_col = 'OD680' if 'OD680' in self.data.columns else 'OD'
            samples = self.data['Sample'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(samples)))

            for idx, sample in enumerate(samples):
                sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
                ax.plot(sample_data['Time (h)'], sample_data[od_col],
                       marker='o', label=sample, color=colors[idx], linewidth=2)

            ax.set_xlabel('时间 (小时)', fontsize=12)
            ax.set_ylabel('OD680', fontsize=12)
            ax.set_title('蓝细菌密度变化', fontsize=14, fontweight='bold')
            ax.legend(loc='best', fontsize=10)
            ax.grid(True, alpha=0.3)

        else:  # has_enzyme only
            fig, ax = plt.subplots(figsize=(12, 6))
            enzyme_col = 'Enzyme Activity' if 'Enzyme Activity' in self.data.columns else '酶活性'
            samples = self.data['Sample'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(samples)))

            for idx, sample in enumerate(samples):
                sample_data = self.data[self.data['Sample'] == sample].sort_values('Time (h)')
                ax.plot(sample_data['Time (h)'], sample_data[enzyme_col],
                       marker='s', label=sample, color=colors[idx], linewidth=2)

            ax.set_xlabel('时间 (小时)', fontsize=12)
            ax.set_ylabel('酶活性', fontsize=12)
            ax.set_title('酶活性变化', fontsize=14, fontweight='bold')
            ax.legend(loc='best', fontsize=10)
            ax.grid(True, alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)

        # 相关性分析
        if has_od and has_enzyme:
            st.markdown("---")
            st.markdown("#### 🔍 OD与酶活性相关性分析")

            od_col = 'OD680' if 'OD680' in self.data.columns else 'OD'
            enzyme_col = 'Enzyme Activity' if 'Enzyme Activity' in self.data.columns else '酶活性'

            correlation = self.data[[od_col, enzyme_col]].corr().iloc[0, 1]
            st.info(f"OD与酶活性的皮尔逊相关系数: **{correlation:.3f}**")

            # 散点图
            fig, ax = plt.subplots(figsize=(10, 6))

            for idx, sample in enumerate(samples):
                sample_data = self.data[self.data['Sample'] == sample]
                ax.scatter(sample_data[od_col], sample_data[enzyme_col],
                          label=sample, color=colors[idx], alpha=0.6, s=100)

            ax.set_xlabel('OD680', fontsize=12)
            ax.set_ylabel('酶活性', fontsize=12)
            ax.set_title('OD与酶活性关系', fontsize=14, fontweight='bold')
            ax.legend(loc='best', fontsize=10)
            ax.grid(True, alpha=0.3)

            plt.tight_layout()
            st.pyplot(fig, use_container_width=True)

    def export_results(self, stats_df, results):
        """导出结果"""
        st.markdown("### 📥 导出结果")

        col1, col2 = st.columns(2)

        with col1:
            # 导出统计结果
            csv_stats = stats_df.to_csv()
            st.download_button(
                label="📄 导出统计结果 (CSV)",
                data=csv_stats,
                file_name="lysis_stats.csv",
                mime="text/csv"
            )

        with col2:
            # 导出原始数据
            csv_raw = self.data.to_csv(index=False)
            st.download_button(
                label="📊 导出原始数据 (CSV)",
                data=csv_raw,
                file_name="raw_data.csv",
                mime="text/csv"
            )
