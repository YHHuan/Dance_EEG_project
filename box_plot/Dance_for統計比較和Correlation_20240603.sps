* Encoding: UTF-8.


GET DATA
  /TYPE=XLSX
  /FILE='K:\My Drive\BML\Colleagues\ckc\Dance 2022\dance_movement\for '+
    'SPSS統計比較和Correlation用的值_20240603.xlsx'
  /SHEET=name 'for統計比較和Correlation用的值_20240603'
  /CELLRANGE=FULL
  /READNAMES=ON
  /LEADINGSPACES IGNORE=YES
  /TRAILINGSPACES IGNORE=YES
  /DATATYPEMIN PERCENTAGE=95.0
  /HIDDEN IGNORE=YES.
EXECUTE.
DATASET NAME DataSet1 WINDOW=FRONT.


* Analyze > Descriptive Statistics > Descriptives: 生出一般 parametric 的 Descriptive statistics (mean, standard deviation, etc.).
DESCRIPTIVES VARIABLES=動作序列記憶logw4 動作序列記憶logw15 動作序列記憶logw15w4_相減後log 動作序列記憶logw15logw4_log後相減 
    律動感logw4 律動感logw15 律動感logw15w4_相減後log 律動感logw15logw4_log後相減 注視logw4 注視logw15 注視logw15w4_相減後log 
    注視logw15logw4_log後相減 時間感logw4 時間感logw15 時間感logw15w4_相減後log 時間感logw15logw4_log後相減 空間感logw4 空間感logw15 
    空間感logw15w4_相減後log 空間感logw15logw4_log後相減 動作序列記憶w4原始分數 動作序列記憶w15原始分數 動作序列記憶w15w4原始分數 律動感w4原始分數 
    律動感w15原始分數 律動感w15w4原始分數 注視w4原始分數 注視w15原始分數 注視w15w4原始分數 時間感w4原始分數 時間感w15原始分數 時間感w15w4原始分數 空間感w4原始分數 
    空間感w15原始分數 空間感w15w4原始分數 動作序列記憶w4百分比 動作序列記憶w15百分比 動作序列記憶w15百分比w14百分比 律動感w4百分比 律動感w15百分比 
    律動感w15百分比w14百分比 注視w4百分比 注視w15百分比 注視w15百分比w14百分比 時間感w4百分比 時間感w15百分比 時間感w15百分比w14百分比 空間感w4百分比 
    空間感w15百分比 空間感w15百分比w14百分比
  /STATISTICS=MEAN STDDEV VARIANCE RANGE MIN MAX SEMEAN KURTOSIS SKEWNESS.


*  第一種方式：舊的跑法
 * Analyze > Nonparametric > Legacy > 2 Related samples
    生出做 Table 需要的 median (50%), IQR (Q1 25%, Q3 75%) 等 Descriptive statistics
    可一次多選成對比較.
NPAR TESTS
  /WILCOXON=動作序列記憶logw4 律動感logw4 注視logw4 時間感logw4 空間感logw4 動作序列記憶w4原始分數 律動感w4原始分數 注視w4原始分數 
    時間感w4原始分數 空間感w4原始分數 動作序列記憶w4百分比 律動感w4百分比 注視w4百分比 時間感w4百分比 空間感w4百分比 WITH 動作序列記憶logw15 律動感logw15 
    注視logw15 時間感logw15 空間感logw15 動作序列記憶w15原始分數 律動感w15原始分數 注視w15原始分數 時間感w15原始分數 空間感w15原始分數 動作序列記憶w15百分比 
    律動感w15百分比 注視w15百分比 時間感w15百分比 空間感w15百分比 (PAIRED)
  /SIGN=動作序列記憶logw4 律動感logw4 注視logw4 時間感logw4 空間感logw4 動作序列記憶w4原始分數 律動感w4原始分數 注視w4原始分數 時間感w4原始分數 
    空間感w4原始分數 動作序列記憶w4百分比 律動感w4百分比 注視w4百分比 時間感w4百分比 空間感w4百分比 WITH 動作序列記憶logw15 律動感logw15 注視logw15 
    時間感logw15 空間感logw15 動作序列記憶w15原始分數 律動感w15原始分數 注視w15原始分數 時間感w15原始分數 空間感w15原始分數 動作序列記憶w15百分比 律動感w15百分比 
    注視w15百分比 時間感w15百分比 空間感w15百分比 (PAIRED)
  /STATISTICS DESCRIPTIVES QUARTILES
  /MISSING ANALYSIS.




* 另一種方式：一次跑一對；根據目前樣本值(sample data)，自動選擇適合的統計檢定(test)；有比較詳細的統計值
    Nonparametric Tests: Related Samples
    Analyze > Nonparametric > Related samples
    一次跑一對
    根據目前樣本值(sample data)，自動選擇適合的統計檢定(test)；有比較詳細的統計值.

***** 以下五個 取 Log.
NPTESTS 
  /RELATED TEST(動作序列記憶logw4 動作序列記憶logw15) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(律動感logw4 律動感logw15) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(注視logw4 注視logw15) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(時間感logw4 時間感logw15) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(空間感logw4 空間感logw15) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.


***** 以下五個 原始分數
*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(動作序列記憶w4原始分數 動作序列記憶w15原始分數) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(律動感w4原始分數 律動感w15原始分數) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(注視w4原始分數 注視w15原始分數) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(時間感w4原始分數 時間感w15原始分數) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(空間感w4原始分數 空間感w15原始分數) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.



****** 以下五個百分比.
*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(動作序列記憶w4百分比 動作序列記憶w15百分比) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(律動感w4百分比 律動感w15百分比) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(注視w4百分比 注視w15百分比) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(時間感w4百分比 時間感w15百分比) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.

*Nonparametric Tests: Related Samples. 
NPTESTS 
  /RELATED TEST(空間感w4百分比 空間感w15百分比) 
  /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE
  /CRITERIA ALPHA=0.05  CILEVEL=95.


