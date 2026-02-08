import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy.optimize import curve_fit
from scipy.integrate import odeint

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class GrowthPredictorApp:
    def __init__(self):
        self.phage_data = None
        self.cyanobacteria_data = None

    def run(self):
        st.markdown("""
        **功能说明**：
        - 基于Lotka-Volterra模型预测噬藻体-蓝细菌相互作用
        - 输入初始条件，自动生成增殖曲线
        - 推荐最优取样时间点
        - 支持多培养条件对比
        """)

        st.markdown("---")

        # 参数设置区
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### ⚙️ 初始条件设置")

            initial_phage_titer = st.number_input(
                "初始噬藻体滴度 (PFU/mL)",
                min_value=1.0,
                max_value=10000000.0,
                value=1000.0,
                step=100.0,
                help="实验开始时的噬藻体浓度"
            )

            initial_cyano_density = st.number_input(
                "初始蓝细菌密度 (OD680)",
                min_value=0.1,
                max_value=2.0,
                value=0.5,
                step=0.1,
                help="实验开始时的蓝细菌密度"
            )

            simulation_time = st.number_input(
                "模拟时长 (小时)",
                min_value=10,
                max_value=120,
                value=72,
                step=6,
                help="模拟的时间范围"
            )

        with col2:
            st.markdown("### 🌡️ 培养条件")

            temperature = st.slider(
                "温度 (°C)",
                min_value=15,
                max_value=40,
                value=28,
                help="培养温度，影响生长速率"
            )

            ph = st.slider(
                "pH值",
                min_value=6.0,
                max_value=9.0,
                value=7.5,
                step=0.5,
                help="培养液的pH值"
            )

            # 基于条件自动调整参数
            self.adjust_parameters_by_conditions(temperature, ph)

        st.markdown("---")

        # 模型参数
        st.markdown("### 📊 模型参数（可调整）")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            r_cyano = st.number_input(
                "蓝细菌增长率 (r1)",
                min_value=0.01,
                max_value=2.0,
                value=0.1,
                step=0.01,
                format="%.3f",
                help="蓝细菌的内禀增长率"
            )

        with col2:
            r_phage = st.number_input(
                "噬藻体增长率 (r2)",
                min_value=0.1,
                max_value=5.0,
                value=1.0,
                step=0.1,
                format="%.3f",
                help="噬藻体的内禀增长率"
            )

        with col3:
            K_cyano = st.number_input(
                "蓝细菌环境容量 (K1)",
                min_value=0.5,
                max_value=3.0,
                value=1.5,
                step=0.1,
                format="%.2f",
                help="蓝细菌的最大环境容纳量"
            )

        with col4:
            alpha = st.number_input(
                "捕食效率 (α)",
                min_value=0.001,
                max_value=0.1,
                value=0.01,
                step=0.001,
                format="%.4f",
                help="噬藻体对蓝细菌的捕食效率"
            )

        # 添加对比条件
        st.markdown("---")
        st.markdown("### 🔄 添加对比条件")

        add_comparison = st.checkbox("添加对比条件", help="与不同培养条件进行对比")

        comparison_scenarios = []

        if add_comparison:
            num_comparisons = st.number_input(
                "对比条件数量",
                min_value=1,
                max_value=5,
                value=2,
                help="添加多少种对比条件"
            )

            st.markdown("#### 设置对比条件")

            for i in range(num_comparisons):
                with st.expander(f"对比条件 {i+1}", expanded=i == 0):
                    comp_temp = st.slider(
                        f"温度 {i+1} (°C)",
                        min_value=15,
                        max_value=40,
                        value=25 + i * 2
                    )

                    comp_ph = st.slider(
                        f"pH值 {i+1}",
                        min_value=6.0,
                        max_value=9.0,
                        value=7.0 + i * 0.5,
                        step=0.5
                    )

                    comp_r_phage = r_phage * (1 + (comp_temp - 28) * 0.02)
                    comp_r_phage *= (1 + (comp_ph - 7.5) * 0.01)

                    comparison_scenarios.append({
                        'name': f'条件 {i+1} ({comp_temp}°C, pH{comp_ph})',
                        'temperature': comp_temp,
                        'pH': comp_ph,
                        'r_phage': comp_r_phage,
                        'initial_phage': initial_phage_titer,
                        'initial_cyano': initial_cyano_density
                    })

        # 运行预测
        st.markdown("---")

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            run_button = st.button("🚀 运行预测模型", type="primary", use_container_width=True)

        if run_button:
            with st.spinner("正在模拟生长曲线..."):
                # 运行主场景
                time_points = np.linspace(0, simulation_time, 200)
                main_results = self.lotka_volterra_model(
                    initial_phage_titer,
                    initial_cyano_density,
                    time_points,
                    r_cyano,
                    r_phage,
                    K_cyano,
                    alpha
                )

                # 运行对比场景
                comparison_results = []
                for scenario in comparison_scenarios:
                    comp_results = self.lotka_volterra_model(
                        scenario['initial_phage'],
                        scenario['initial_cyano'],
                        time_points,
                        r_cyano,
                        scenario['r_phage'],
                        K_cyano,
                        alpha
                    )
                    comp_results['name'] = scenario['name']
                    comparison_results.append(comp_results)

                # 显示结果
                self.display_predictions(
                    main_results,
                    comparison_results,
                    initial_phage_titer,
                    initial_cyano_density,
                    simulation_time
                )

    def adjust_parameters_by_conditions(self, temperature, ph):
        """根据培养条件调整模型参数"""
        # 温度影响：每升高1°C，增长率增加约2%
        # pH影响：偏离7.5时，增长率降低
        pass

    def lotka_volterra_model(self, initial_phage, initial_cyano, time_points,
                             r_cyano, r_phage, K_cyano, alpha):
        """
        Lotka-Volterra模型（修改版）
        考虑环境容量和捕食关系

        dP/dt = r2 * P * C - δ * P  # 噬藻体增长：依赖于蓝细菌数量
        dC/dt = r1 * C * (1 - C/K1) - α * P * C  # 蓝细菌增长：逻辑增长 - 被噬藻体捕食
        """
        def model(y, t):
            P, C = y
            dPdt = r_phage * P * C - 0.1 * P  # 0.1为噬藻体自然衰亡率
            dCdt = r_cyano * C * (1 - C / K_cyano) - alpha * P * C
            return [dPdt, dCdt]

        y0 = [initial_phage, initial_cyano]
        solution = odeint(model, y0, time_points)

        return {
            'time': time_points,
            'phage_titer': solution[:, 0],
            'cyano_density': solution[:, 1]
        }

    def display_predictions(self, main_results, comparison_results,
                           initial_phage, initial_cyano, simulation_time):
        """显示预测结果"""

        # 1. 关键指标
        st.markdown("### 📈 预测关键指标")

        col1, col2, col3, col4 = st.columns(4)

        # 找到噬藻体峰值时间
        max_phage_idx = np.argmax(main_results['phage_titer'])
        max_phage_time = main_results['time'][max_phage_idx]
        max_phage_value = main_results['phage_titer'][max_phage_idx]

        # 找到蓝细菌最低点
        min_cyano_idx = np.argmin(main_results['cyano_density'])
        min_cyano_time = main_results['time'][min_cyano_idx]
        min_cyano_value = main_results['cyano_density'][min_cyano_idx]

        with col1:
            st.metric(
                "噬藻体峰值时间",
                f"{max_phage_time:.1f} h",
                help=f"噬藻体滴度达到最大值的时间"
            )

        with col2:
            st.metric(
                "噬藻体峰值滴度",
                f"{max_phage_value:.0e} PFU/mL",
                help=f"噬藻体滴度的最大值"
            )

        with col3:
            st.metric(
                "蓝细菌最低时间",
                f"{min_cyano_time:.1f} h",
                help=f"蓝细菌密度达到最低值的时间"
            )

        with col4:
            st.metric(
                "蓝细菌最低密度",
                f"{min_cyano_value:.3f}",
                help=f"蓝细菌密度的最低值"
            )

        st.markdown("---")

        # 2. 推荐取样时间
        st.markdown("### 🎯 推荐取样时间点")

        sampling_points = self.recommend_sampling_points(main_results)

        sampling_df = pd.DataFrame(sampling_points)
        st.dataframe(sampling_df, use_container_width=True)

        st.info("""
        💡 **取样建议**：
        - **早期**：接种后2-4小时，监测初始感染情况
        - **中期**：8-12小时，噬藻体快速增殖期
        - **峰值期**：20-24小时，噬藻体滴度接近峰值
        - **后期**：36-48小时，观察溶藻效果和系统恢复
        """)

        st.markdown("---")

        # 3. 生长曲线图
        st.markdown("### 📊 噬藻体-蓝细菌生长曲线")

        fig = self.plot_growth_curves(main_results, comparison_results)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # 4. 比例关系分析
        st.markdown("### 🔍 噬藻体与蓝细菌比例分析")

        fig2 = self.plot_ratio_curve(main_results)
        st.plotly_chart(fig2, use_container_width=True)

        # 计算关键比例
        initial_ratio = initial_phage / initial_cyano
        max_ratio = np.max(main_results['phage_titer'] / main_results['cyano_density'])

        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "初始噬藻体/蓝细菌比",
                f"{initial_ratio:.2e}",
                help="实验开始时的比例"
            )
        with col2:
            st.metric(
                "最大噬藻体/蓝细菌比",
                f"{max_ratio:.2e}",
                help="模拟期间的最大比例"
            )

        st.markdown("---")

        # 5. 场景对比
        if comparison_results:
            st.markdown("### 🔄 不同培养条件对比")

            fig3 = self.plot_comparison_scenarios(main_results, comparison_results)
            st.plotly_chart(fig3, use_container_width=True)

            # 对比表
            comparison_table = []
            for i, comp in enumerate(comparison_results):
                max_phage = np.max(comp['phage_titer'])
                min_cyano = np.min(comp['cyano_density'])
                comparison_table.append({
                    '条件': comp['name'],
                    '最大噬藻体滴度 (PFU/mL)': f"{max_phage:.2e}",
                    '最低蓝细菌密度 (OD)': f"{min_cyano:.3f}",
                    '溶藻效率 (%)': f"{(initial_cyano - min_cyano) / initial_cyano * 100:.1f}"
                })

            comparison_df = pd.DataFrame(comparison_table)
            st.dataframe(comparison_df, use_container_width=True)

            # 推荐
            best_condition = comparison_df.loc[comparison_df['溶藻效率 (%)'].astype(float).idxmax()]
            st.success(f"""
            ✨ **推荐条件**: {best_condition['条件']}
            该条件下溶藻效率最高，建议优先采用。
            """)

        st.markdown("---")

        # 6. 数据导出
        st.markdown("### 📥 导出预测数据")

        # 生成导出数据
        export_data = pd.DataFrame({
            'Time (h)': main_results['time'],
            'Phage Titer (PFU/mL)': main_results['phage_titer'],
            'Cyano Density (OD)': main_results['cyano_density']
        })

        csv = export_data.to_csv(index=False)
        st.download_button(
            label="📄 下载预测数据 (CSV)",
            data=csv,
            file_name=f"growth_prediction_{temperature}_{ph}.csv",
            mime="text/csv"
        )

    def recommend_sampling_points(self, results):
        """推荐取样时间点"""
        phage_titer = results['phage_titer']
        cyano_density = results['cyano_density']
        time = results['time']

        # 定义关键事件
        events = []

        # 1. 噬藻体快速增殖期（增长率最大的时间点）
        phage_growth_rate = np.gradient(phage_titer)
        max_growth_idx = np.argmax(phage_growth_rate)
        events.append({
            '阶段': '快速增殖期',
            '时间 (h)': f"{time[max_growth_idx]:.1f}",
            '噬藻体滴度': f"{phage_titer[max_growth_idx]:.2e} PFU/mL",
            '蓝细菌密度': f"{cyano_density[max_growth_idx]:.3f}",
            '取样目的': '噬藻体增殖最活跃期'
        })

        # 2. 噬藻体峰值
        max_phage_idx = np.argmax(phage_titer)
        events.append({
            '阶段': '噬藻体峰值',
            '时间 (h)': f"{time[max_phage_idx]:.1f}",
            '噬藻体滴度': f"{phage_titer[max_phage_idx]:.2e} PFU/mL",
            '蓝细菌密度': f"{cyano_density[max_phage_idx]:.3f}",
            '取样目的': '噬藻体滴度达到最大'
        })

        # 3. 蓝细菌快速下降期
        cyano_decline_rate = np.gradient(cyano_density)
        min_decline_idx = np.argmin(cyano_decline_rate)
        events.append({
            '阶段': '快速溶藻期',
            '时间 (h)': f"{time[min_decline_idx]:.1f}",
            '噬藻体滴度': f"{phage_titer[min_decline_idx]:.2e} PFU/mL",
            '蓝细菌密度': f"{cyano_density[min_decline_idx]:.3f}",
            '取样目的': '蓝细菌快速被裂解'
        })

        # 4. 蓝细菌最低点
        min_cyano_idx = np.argmin(cyano_density)
        events.append({
            '阶段': '蓝细菌最低点',
            '时间 (h)': f"{time[min_cyano_idx]:.1f}",
            '噬藻体滴度': f"{phage_titer[min_cyano_idx]:.2e} PFU/mL",
            '蓝细菌密度': f"{cyano_density[min_cyano_idx]:.3f}",
            '取样目的': '溶藻效果最明显'
        })

        # 5. 标准取样点（2, 4, 8, 12, 24, 48小时）
        standard_times = [2, 4, 8, 12, 24, 48]
        for t in standard_times:
            if t <= max(time):
                idx = np.argmin(np.abs(time - t))
                events.append({
                    '阶段': f'标准取样 {t}h',
                    '时间 (h)': f"{t:.0f}",
                    '噬藻体滴度': f"{phage_titer[idx]:.2e} PFU/mL",
                    '蓝细菌密度': f"{cyano_density[idx]:.3f}",
                    '取样目的': '常规监测'
                })

        return events

    def plot_growth_curves(self, main_results, comparison_results):
        """绘制生长曲线"""
        fig = go.Figure()

        # 主场景
        fig.add_trace(go.Scatter(
            x=main_results['time'],
            y=main_results['phage_titer'],
            mode='lines',
            name='噬藻体滴度 (主场景)',
            line=dict(color='red', width=2),
            yaxis='y'
        ))

        fig.add_trace(go.Scatter(
            x=main_results['time'],
            y=main_results['cyano_density'],
            mode='lines',
            name='蓝细菌密度 (主场景)',
            line=dict(color='blue', width=2),
            yaxis='y2'
        ))

        # 对比场景
        colors = ['green', 'orange', 'purple', 'pink', 'gray']
        for i, comp in enumerate(comparison_results):
            fig.add_trace(go.Scatter(
                x=comp['time'],
                y=comp['phage_titer'],
                mode='lines',
                name=f'噬藻体 ({comp["name"]})',
                line=dict(color=colors[i], width=1.5, dash='dot'),
                yaxis='y',
                visible='legendonly'
            ))

        fig.update_layout(
            title='噬藻体-蓝细菌相互作用预测曲线',
            xaxis_title='时间 (小时)',
            yaxis=dict(
                title='噬藻体滴度 (PFU/mL)',
                titlefont=dict(color='red'),
                tickfont=dict(color='red'),
                type='log'
            ),
            yaxis2=dict(
                title='蓝细菌密度 (OD)',
                titlefont=dict(color='blue'),
                tickfont=dict(color='blue'),
                overlaying='y',
                side='right'
            ),
            legend=dict(x=0.7, y=0.95),
            height=600,
            hovermode='x unified'
        )

        return fig

    def plot_ratio_curve(self, results):
        """绘制比例曲线"""
        ratio = results['phage_titer'] / results['cyano_density']

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=results['time'],
            y=ratio,
            mode='lines',
            name='噬藻体/蓝细菌比',
            line=dict(color='purple', width=2)
        ))

        fig.update_layout(
            title='噬藻体与蓝细菌比例随时间变化',
            xaxis_title='时间 (小时)',
            yaxis_title='噬藻体滴度 / 蓝细菌密度',
            yaxis_type='log',
            height=400,
            hovermode='x unified'
        )

        return fig

    def plot_comparison_scenarios(self, main_results, comparison_results):
        """绘制多场景对比"""
        fig = go.Figure()

        # 主场景 - 蓝细菌
        fig.add_trace(go.Scatter(
            x=main_results['time'],
            y=main_results['cyano_density'],
            mode='lines',
            name='主场景',
            line=dict(color='blue', width=3)
        ))

        # 对比场景
        colors = ['green', 'orange', 'purple', 'pink', 'gray']
        for i, comp in enumerate(comparison_results):
            fig.add_trace(go.Scatter(
                x=comp['time'],
                y=comp['cyano_density'],
                mode='lines',
                name=comp['name'],
                line=dict(color=colors[i], width=2)
            ))

        fig.update_layout(
            title='不同培养条件下蓝细菌密度对比',
            xaxis_title='时间 (小时)',
            yaxis_title='蓝细菌密度 (OD)',
            height=500,
            hovermode='x unified'
        )

        return fig
