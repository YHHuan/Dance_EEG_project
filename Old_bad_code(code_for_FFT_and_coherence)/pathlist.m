
%% get path list  輸入你要的絕對位置會得到陣列輸出所有資料
function [pathlist] = pathlist(path) 

p = genpath(path);
length_p = size(p,2);%字串p的長度
pathlist = {};%建立一個單元陣列，陣列的每個單元中包含一個目錄
temp = [];
for i = 1:length_p %尋找分割符';'，一旦找到，則將路徑temp寫入path陣列中
    if p(i) ~= ';'
        temp = [temp p(i)];
    else
        temp = [temp '\']; %在路徑的最後加入 '\'
        pathlist = [pathlist ; temp];
        temp = [];
    end
end
clear p length_p temp;
