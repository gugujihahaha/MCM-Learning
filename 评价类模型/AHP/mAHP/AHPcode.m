%% 层次分析法
%非一致矩阵需要一致性检验，先一致性检验，通过后才能求矩阵

%% 获取判断矩阵
disp("请输入判断矩阵A")
A=input("A=");
[n,n]=size(A);

%% 方法1：算术平均法求权重
Sum_A=sum(A);%将A矩阵按列求和
SUM_A=repmat(Sum_A,n,1);%B=repmat(A,m,n):将矩阵复制m*n,把A复制m*n块，B由m*n个A平铺而成
Stand_A=A./SUM_A;

disp("算术平均法权重结果为:");
w1=sum(Stand_A,2)./n;%按行求和
disp(w1)

%% 方法2：特征值法求权重
[V,D]=eig(A)
Max_eig=max(max(D));%先按列求最大值，得到行向量，再从行向量里面求最大值
[r,c]=find(D==Max_eig,1);%Max_eig出现在D中的位置r行c列
disp("特征值法求权重的结果为：");
w2=V(:,c)./sum(V(:,c));
disp(w2)

%% 平均
disp("两种方法的平均权重为：")
disp((w1+w2)./2);

%% 计算一致性比例CR
CI=(Max_eig-n)./(n-1);
RI=[0 0.0001 0.52 0.89 1.12]%n=2时应该为0，但是分母不能为0，所有稍微改成0.0001
CR=CI/RI(n);
disp("最大特征值为：");
disp(Max_eig);
disp("一致性指标CI=");disp(CI);
disp("一致性比例CR=");disp(CR);
if CR<0.10
    disp("一致性检验通过");
else
    disp("一致性检验不通过");
end