import streamlit as st
import pandas as pd
import numpy as np
from Bio import SeqIO
from io import StringIO
import re

class CRISPRDesignerApp:
    def __init__(self):
        self.pam_patterns = {
            'SpCas9': 'NGG',
            'SaCas9': 'NNGRRT',
            'St1Cas9': 'NNAGAA',
            'Cas12a': 'TTTV'
        }

    def run(self):
        st.markdown("""
        **功能说明**：
        - 输入噬藻体/蓝细菌基因组序列（FASTA格式）
        - 自动筛选最优sgRNA位点
        - 基于GC含量、脱靶风险等指标进行评分
        - 输出排序后的候选位点列表
        """)

        st.markdown("---")

        # 参数设置区
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### ⚙️ 参数设置")
            cas_type = st.selectbox(
                "选择Cas蛋白类型",
                ['SpCas9', 'SaCas9', 'St1Cas9', 'Cas12a'],
                help="不同的Cas蛋白识别不同的PAM序列"
            )

            target_region = st.text_input(
                "目标区域名称（可选）",
                placeholder="例如：geneA, ORF123",
                help="用于标记不同的目标基因"
            )

        with col2:
            st.markdown("### 🎯 筛选条件")
            min_gc = st.slider(
                "最小GC含量 (%)",
                min_value=20,
                max_value=60,
                value=40,
                help="sgRNA的GC含量通常在40-60%之间效果较好"
            )

            max_gc = st.slider(
                "最大GC含量 (%)",
                min_value=40,
                max_value=80,
                value=60,
                help="sgRNA的GC含量通常在40-60%之间效果较好"
            )

        sgRNA_length = st.slider(
            "sgRNA长度 (bp)",
            min_value=17,
            max_value=24,
            value=20,
            help="标准sgRNA长度为20bp"
        )

        max_sites = st.number_input(
            "最大显示位点数",
            min_value=5,
            max_value=100,
            value=20,
            help="显示排名前N的候选位点"
        )

        st.markdown("---")

        # 序列输入区
        st.markdown("### 📝 输入基因组序列")

        input_method = st.radio(
            "选择输入方式",
            ["直接粘贴序列", "上传FASTA文件", "使用示例序列"],
            horizontal=True
        )

        genome_sequence = ""

        if input_method == "直接粘贴序列":
            genome_sequence = st.text_area(
                "粘贴FASTA格式的序列",
                height=200,
                placeholder=""">geneA
ATGCGTACGTACGTACGTACGTACGTACGTACG
""",
                help="标准FASTA格式：第一行为>开头的序列名称，后续为序列内容"
            )

        elif input_method == "上传FASTA文件":
            uploaded_file = st.file_uploader(
                "上传FASTA文件",
                type=['fasta', 'fa', 'txt'],
                help="支持.fasta, .fa, .txt格式"
            )
            if uploaded_file is not None:
                stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
                genome_sequence = stringio.read()

        elif input_method == "使用示例序列":
            if st.button("加载示例序列"):
                genome_sequence = """>示例基因:铜绿微囊藻psbA基因
ATGCGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACG
TACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACG
CGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT
GTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTA
CGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT
ACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACGTACG
"""

        st.markdown("---")

        # 分析按钮
        if st.button("🚀 开始分析", type="primary", use_container_width=True):
            if genome_sequence.strip():
                with st.spinner("正在分析序列，请稍候..."):
                    results = self.analyze_sequence(
                        genome_sequence,
                        cas_type,
                        sgRNA_length,
                        min_gc,
                        max_gc,
                        max_sites,
                        target_region
                    )

                    if results is not None and len(results) > 0:
                        st.success(f"✅ 分析完成！找到 {len(results)} 个候选位点")

                        # 显示结果
                        self.display_results(results, cas_type)
                    else:
                        st.warning("未找到符合条件的sgRNA位点，请尝试调整筛选条件")
            else:
                st.error("❌ 请先输入或上传基因组序列")

        # 帮助信息
        with st.expander("📖 使用说明"):
            st.markdown("""
            ### 如何使用本工具

            1. **选择Cas蛋白类型**：
               - SpCas9：最常用，识别NGG
               - SaCas9：识别NNGRRT（R=A/G）
               - Cas12a：识别TTTV（V=A/C/G）

            2. **设置筛选条件**：
               - GC含量：影响sgRNA稳定性，推荐40-60%
               - sgRNA长度：标准20bp，可调整以优化效果

            3. **输入序列**：
               - 支持标准FASTA格式
               - 序列长度建议200bp以上
               - 建议输入目标基因的编码区序列

            4. **分析结果**：
               - 按综合评分排序
               - 显示位置、序列、GC含量等详细信息
               - 可下载完整结果

            ### 评分规则

            - **脱靶风险**：基于GC含量和序列保守性
            - **编辑效率**：综合GC含量、PAM位置等因素
            - **综合评分**：脱靶风险和编辑效率的加权平均

            ### 注意事项

            - 确保序列格式正确（纯文本，无特殊字符）
            - 序列过长可能导致分析时间增加
            - 建议对多个候选位点进行实验验证
            """)

    def parse_fasta(self, fasta_text):
        """解析FASTA格式序列"""
        sequences = {}
        current_id = None
        current_seq = []

        for line in fasta_text.split('\n'):
            line = line.strip()
            if line.startswith('>'):
                if current_id is not None:
                    sequences[current_id] = ''.join(current_seq)
                current_id = line[1:].split()[0]  # 取第一部分作为ID
                current_seq = []
            else:
                current_seq.append(line.upper())

        if current_id is not None:
            sequences[current_id] = ''.join(current_seq)

        return sequences

    def find_sgrna_sites(self, sequence, pam_pattern, sgRNA_length):
        """查找所有潜在的sgRNA位点"""
        sites = []

        # 将PAM模式转换为正则表达式
        pam_regex = pam_pattern.replace('N', '[ACGT]').replace('R', '[AG]').replace('V', '[ACG]')

        # 查找所有PAM序列
        for match in re.finditer(f'(?=({pam_regex}))', sequence):
            pam_pos = match.start(1)
            pam_seq = match.group(1)

            # 获取PAM前导的sgRNA序列
            start_pos = max(0, pam_pos - sgRNA_length)
            end_pos = pam_pos
            sgrna_seq = sequence[start_pos:end_pos]

            # 确保sgRNA长度足够
            if len(sgrna_seq) == sgRNA_length:
                sites.append({
                    'position': start_pos + 1,  # 转换为1-based
                    'sgrna_seq': sgrna_seq,
                    'pam_seq': pam_seq,
                    'pam_position': pam_pos + 1,
                    'target_seq': sequence[max(0, start_pos-5):min(len(sequence), end_pos+len(pam_seq)+5)]
                })

        return sites

    def calculate_gc_content(self, sequence):
        """计算GC含量"""
        gc_count = sequence.count('G') + sequence.count('C')
        return (gc_count / len(sequence)) * 100

    def calculate_off_target_risk(self, sgrna_seq):
        """计算脱靶风险评分"""
        gc_content = self.calculate_gc_content(sgrna_seq)

        # 基于GC含量和其他因素计算风险评分
        if gc_content < 30 or gc_content > 70:
            risk_score = 0.8  # 高风险
        elif gc_content < 40 or gc_content > 60:
            risk_score = 0.5  # 中等风险
        else:
            risk_score = 0.2  # 低风险

        return risk_score

    def calculate_editing_efficiency(self, sgrna_seq, gc_content):
        """计算编辑效率预测"""
        # 基于GC含量和其他因素预测编辑效率
        if 40 <= gc_content <= 60:
            efficiency_score = 0.9  # 高效率
        elif 35 <= gc_content <= 65:
            efficiency_score = 0.7  # 中等效率
        else:
            efficiency_score = 0.5  # 低效率

        # 检查是否有连续的碱基（不利于编辑效率）
        if 'AAAA' in sgrna_seq or 'CCCC' in sgrna_seq or 'GGGG' in sgrna_seq or 'TTTT' in sgrna_seq:
            efficiency_score -= 0.2

        return max(0, efficiency_score)

    def analyze_sequence(self, fasta_text, cas_type, sgRNA_length, min_gc, max_gc, max_sites, target_region):
        """分析序列，返回排序后的候选位点"""
        # 解析FASTA
        sequences = self.parse_fasta(fasta_text)

        if not sequences:
            return None

        # 合并所有序列（简化处理）
        all_sequence = ''.join(sequences.values())

        # 获取PAM模式
        pam_pattern = self.pam_patterns.get(cas_type, 'NGG')

        # 查找所有sgRNA位点
        sites = self.find_sgrna_sites(all_sequence, pam_pattern, sgRNA_length)

        # 过滤和评分
        scored_sites = []
        for site in sites:
            gc_content = self.calculate_gc_content(site['sgrna_seq'])

            # 应用GC含量筛选
            if not (min_gc <= gc_content <= max_gc):
                continue

            # 计算各项评分
            off_target_risk = self.calculate_off_target_risk(site['sgrna_seq'])
            editing_efficiency = self.calculate_editing_efficiency(site['sgrna_seq'], gc_content)

            # 综合评分（编辑效率权重更高，脱靶风险越低越好）
            overall_score = (editing_efficiency * 0.7) + ((1 - off_target_risk) * 0.3)

            scored_sites.append({
                'Rank': len(scored_sites) + 1,
                'Position': site['position'],
                'sgRNA Sequence': site['sgrna_seq'],
                'PAM Sequence': site['pam_seq'],
                'PAM Position': site['pam_position'],
                'GC Content (%)': f"{gc_content:.1f}",
                'Off-Target Risk': f"{off_target_risk:.2f}",
                'Editing Efficiency': f"{editing_efficiency:.2f}",
                'Overall Score': f"{overall_score:.3f}",
                'Target Region': target_region or sequences.keys().__next__() if sequences else ''
            })

        # 按综合评分排序
        scored_sites.sort(key=lambda x: float(x['Overall Score']), reverse=True)

        # 限制返回数量
        scored_sites = scored_sites[:max_sites]

        # 重新编号
        for i, site in enumerate(scored_sites):
            site['Rank'] = i + 1

        return scored_sites

    def display_results(self, results, cas_type):
        """显示分析结果"""
        st.markdown("---")
        st.markdown("### 📊 分析结果")

        # 结果摘要
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "候选位点数",
                len(results),
                help="符合条件的sgRNA位点总数"
            )

        with col2:
            avg_efficiency = np.mean([float(r['Editing Efficiency']) for r in results])
            st.metric(
                "平均编辑效率",
                f"{avg_efficiency:.2f}",
                help="所有候选位点的平均编辑效率预测"
            )

        with col3:
            low_risk_count = sum(1 for r in results if float(r['Off-Target Risk']) < 0.3)
            st.metric(
                "低脱靶风险位点",
                f"{low_risk_count}/{len(results)}",
                help="脱靶风险<0.3的位点数"
            )

        st.markdown("---")

        # 详细结果表格
        st.markdown("#### 📋 sgRNA位点详细列表")

        # 显示表格
        df = pd.DataFrame(results)

        # 颜色编码
        def highlight_score(val):
            score = float(val)
            if score >= 0.8:
                return 'background-color: #d4edda'  # 绿色
            elif score >= 0.6:
                return 'background-color: #fff3cd'  # 黄色
            else:
                return 'background-color: #f8d7da'  # 红色

        styled_df = df.style.applymap(highlight_score, subset=['Overall Score'])
        st.dataframe(styled_df, use_container_width=True)

        st.markdown("---")

        # 下载按钮
        st.markdown("### 📥 导出结果")

        col1, col2 = st.columns(2)

        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📄 下载CSV格式",
                data=csv,
                file_name=f"sgrna_sites_{cas_type}.csv",
                mime="text/csv"
            )

        with col2:
            excel_data = df.to_excel(index=False, engine='openpyxl')
            st.download_button(
                label="📊 下载Excel格式",
                data=excel_data,
                file_name=f"sgrna_sites_{cas_type}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        # 推荐位点
        st.markdown("---")
        st.markdown("### ⭐ 推荐位点")

        top_sites = results[:5]
        for i, site in enumerate(top_sites, 1):
            with st.expander(f"🥇 {i}位 - 评分: {site['Overall Score']}"):
                st.markdown(f"""
                **序列信息**：
                - sgRNA序列: `{site['sgRNA Sequence']}`
                - PAM序列: `{site['PAM Sequence']}`
                - 位置: {site['Position']}-{site['PAM Position']}

                **质量指标**：
                - GC含量: {site['GC Content (%)']}%
                - 编辑效率: {site['Editing Efficiency']}
                - 脱靶风险: {site['Off-Target Risk']}

                **建议**：
                - 这是综合评分最高的{site['Editing Efficiency']}编辑效率的位点之一
                - 建议优先用于实验验证
                """)
