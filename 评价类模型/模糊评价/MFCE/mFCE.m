eval_mat=[0.8,0.15,0.05,0,0;
          0.2,0.6,0.1,0.1,0;
          0.5,0.4,0.1,0,0;
          0.1,0.3,0.5,0.05,0.05;
          0.3,0.5,0.15,0.05,0;
          0.2,0.2,0.4,0.1,0.1;
          0.4,0.4,0.1,0.1,0;
          0.1,0.3,0.3,0.2,0.1;
          0.3,0.2,0.2,0.2,0.1;
          0.1,0.3,0.5,0.1,0;
          0.2,0.3,0.3,0.1,0.1;
          0.2,0.3,0.35,0.15,0;
          0.1,0.3,0.4,0.1,0.1;
          0.1,0.4,0.3,0.1,0.1;
          0.3,0.4,0.2,0.1,0;
          0.1,0.4,0.3,0.1,0.1;
          0.2,0.3,0.4,0.1,0;
          0.4,0.3,0.2,0.1,0];
disp('Eval Matrix:');
disp(eval_mat);
[m,n]=size(eval_mat);

% 输入每个一级属性下第一个二级属性的下标
separation_points=[0,4,9,14];
% 输入每个一级属性下各二级属性的权重
w_mat={[0.2,0.3,0.3,0.2],
       [0.3,0.2,0.1,0.2,0.2],
       [0.1,0.2,0.3,0.2,0.2],
       [0.3,0.2,0.2,0.3]};
% 输入各一级属性的权重
w_vec=[0.4,0.3,0.2,0.1];

% 计算一级评判向量与二级评判矩阵
separation_points(end+1)=m;
eval_mat_second=[];
for i=1:length(separation_points)-1
    eval_mat_second=[eval_mat_second;w_mat{i}*eval_mat(separation_points(i)+1:separation_points(i+1),:)];
end
disp('The final-level evaluation vector are:');
disp(eval_mat_second);

% 计算二级评判向量
eval_vec=w_vec*eval_mat_second;
disp('The ultimate evaluation vectoe is:');
disp(eval_vec);