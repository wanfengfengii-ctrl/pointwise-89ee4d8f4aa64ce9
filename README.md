# 测振卷工作台

采集台交付按原刻度记录的有符号 16 位小端样本。批号为 1 到 4294967295，批正文为 2 到 134217728 字节且长度为偶数。分片可为空或切在任一样本中间。一个在役卷同一时刻只有一个写入端。卷文件从空文件开始使用，故障切点在卷头已写完后的批次内。旧封存卷为只读 V1 交班件，保留原样读取。旧在役卷跨版本续录无需兼容，修复后的在役卷须能原地中断和续录。

## 录入与复核

生产接口为 vib.append.Appender(stream).record(batch, size, parts)，其中 stream 是可寻址的二进制追加流，size 是本批样本正文的字节数。已有文件应以 a+b 打开。录入结束无需关闭卷即可复核。vib.review.ReviewCursor(path, chunk_size) 支持 with，poll() 返回自本游标上一轮以来新核得的 Summary。空读返回空列表，游标可继续轮询。Summary.as_dict() 给出 batch、samples、peak_to_peak。不同批次按物理顺序报告。读分片大小可取 1 到 65536 字节。

归档格式含批魔数、保留位、批号、正文长度、正文和封记。旧封存卷的固定样例在 fixture_data.py。允许调整在役物理格式。无法验收的批次不产生 Summary。资源负载的跟踪分配在两进程进入各自的录入、复核操作前启用，各取进程内峰值后求和。生成测振夹具的进程在此口径之外。

日常流程可用 python3 -B -m vib append 卷路径 批号 样本文件 采入，由 python3 -B -m vib review 卷路径 --limit 14 复核。读取结果为 JSON，batches 列出逐批摘要，above_limit 列出严格超限的批号。demo.py 展示在役卷轮询和旧封存卷交班。

运行清单 .pointwise-runtime.json 使用 version 1 和 kind cli。setup 是准备命令的 argv 列表，verify 和 demo 分别是业务核验和演示的 argv。全套原回归由 verify 启动。incident.py 和 bench.py 分别运行事故和联合负载，业务结果不符时退出非零。
