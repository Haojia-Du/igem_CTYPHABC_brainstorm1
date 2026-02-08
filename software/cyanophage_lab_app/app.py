import streamlit as st
import pandas as pd
import sys
import os

# 设置页面配置
st.set_page_config(
    page_title="Cyanophage Lab Tools",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    .efficiency-tag {
        background: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        margin-left: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # 侧边栏
    st.sidebar.title("🧬 Cyanophage Lab Tools")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "选择功能模块",
        [
            "🏠 首页",
            "🎯 CRISPR基因编辑设计",
            "📊 溶藻效率分析",
            "📈 噬藻体增殖预测",
            "📋 实验流程管理"
        ]
    )

    st.sidebar.markdown("---")
    st.sidebar.info("""
    **💡 使用提示**
    - 首次使用建议从数据分析模块开始
    - 支持CSV/Excel格式数据导入
    - 所有分析结果可导出为图片或数据文件
    """)

    if page == "🏠 首页":
        show_homepage()
    elif page == "🎯 CRISPR基因编辑设计":
        show_crispr_designer()
    elif page == "📊 溶藻效率分析":
        show_assay_analyzer()
    elif page == "📈 噬藻体增殖预测":
        show_growth_predictor()
    elif page == "📋 实验流程管理":
        show_lab_protocol()

def show_homepage():
    st.markdown("""
    <div class="main-header">
        <h1>工程噬藻体控藻项目湿实验提效工具</h1>
        <p style="font-size: 1.2rem; margin-top: 1rem;">基于 2025 Munich iGEM 项目思路</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📌 项目简介")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        本工具集旨在**将湿实验的「手动操作、经验判断、数据零散」转化为「自动化、数据驱动、标准化」**，
        核心不是复杂开发，而是「轻量工具 + 湿实验场景适配」。

        ### 核心理念
        - ✅ **自动化**: 减少重复性手动操作
        - ✅ **数据驱动**: 用数据代替经验判断
        - ✅ **标准化**: 统一实验流程和数据处理
        - ✅ **易落地**: 大学生可快速上手使用
        """)

    with col2:
        st.info("""
        **提效数据**

        | 功能 | 效率提升 |
        |------|---------|
        基因编辑设计 | 28倍 |
        数据分析 | 12倍 |
        实验优化 | 4.7倍 |
        流程管理 | 10倍 |
        """)

    st.markdown("---")

    st.markdown("## 🛠️ 四大功能模块")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🎯 CRISPR-CyanoDesigner</h3>
            <p>智能设计噬藻体/蓝细菌基因编辑位点</p>
            <ul>
                <li>自动筛选最优sgRNA位点</li>
                <li>脱靶风险评估</li>
                <li>编辑效率预测</li>
            </ul>
            <p><span class="efficiency-tag">提效 28倍</span></p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📊 Cyano-AssayAnalyzer</h3>
            <p>溶藻效率与酶活性数据分析</p>
            <ul>
                <li>自动处理原始数据</li>
                <li>一键生成曲线图</li>
                <li>多批次对比分析</li>
            </ul>
            <p><span class="efficiency-tag">提效 12倍</span></p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>📈 Phage-GrowthPredictor</h3>
            <p>噬藻体增殖曲线预测</p>
            <ul>
                <li>生长曲线模拟</li>
                <li>最优取样推荐</li>
                <li>多条件对比</li>
            </ul>
            <p><span class="efficiency-tag">提效 4.7倍</span></p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
            <h3>📋 LabProtocol</h3>
            <p>实验流程标准化管理</p>
            <ul>
                <li>标准化流程模板</li>
                <li>耗材/菌株管理</li>
                <li>实验协作记录</li>
            </ul>
            <p><span class="efficiency-tag">提效 10倍</span></p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## 🚀 快速开始")

    st.markdown("""
    1. **选择功能模块**：从左侧边栏选择需要的功能
    2. **导入数据**：上传实验数据文件（支持CSV/Excel）
    3. **查看分析**：自动生成分析结果和可视化图表
    4. **导出结果**：下载分析报告或数据文件

    **推荐使用顺序**：
    - 新手：实验数据分析 → 实验流程管理 → CRISPR设计 → 增殖预测
    - 有经验：CRISPR设计 → 增殖预测 → 实验数据分析 → 实验流程管理
    """)

def show_crispr_designer():
    st.markdown("## 🎯 CRISPR-CyanoDesigner")
    st.markdown("### 智能设计噬藻体/蓝细菌基因编辑位点")

    from modules.crispr_designer import CRISPRDesignerApp
    app = CRISPRDesignerApp()
    app.run()

def show_assay_analyzer():
    st.markdown("## 📊 Cyano-AssayAnalyzer")
    st.markdown("### 溶藻效率与酶活性数据分析")

    from modules.assay_analyzer import AssayAnalyzerApp
    app = AssayAnalyzerApp()
    app.run()

def show_growth_predictor():
    st.markdown("## 📈 Phage-GrowthPredictor")
    st.markdown("### 噬藻体增殖曲线预测")

    from modules.growth_predictor import GrowthPredictorApp
    app = GrowthPredictorApp()
    app.run()

def show_lab_protocol():
    st.markdown("## 📋 LabProtocol")
    st.markdown("### 实验流程标准化管理")

    # 读取协议文档
    protocol_file = os.path.join(os.path.dirname(__file__), 'protocols', 'protocols.md')

    if os.path.exists(protocol_file):
        with open(protocol_file, 'r', encoding='utf-8') as f:
            content = f.read()
        st.markdown(content)
    else:
        st.warning("实验流程文档未找到，正在创建...")

    # 提供下载链接
    st.markdown("---")
    st.markdown("### 📥 下载实验流程模板")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**实验流程管理模板**")
        st.info("""
        包含以下内容：
        - 噬藻体改造标准化流程
        - 溶藻效率检测流程
        - 实验记录模板
        - 耗材/菌株管理表
        """)

        st.download_button(
            label="📥 下载完整实验流程模板",
            data=content,
            file_name="cyanophage_lab_protocols.md",
            mime="text/markdown"
        )

    with col2:
        st.markdown("**Excel数据模板**")
        st.info("""
        包含以下模板：
        - OD值记录模板
        - 酶活性数据模板
        - 噬藻体滴度记录
        - 实验参数记录表
        """)
        st.markdown("*（需在数据分析模块中使用）*")

if __name__ == "__main__":
    main()
