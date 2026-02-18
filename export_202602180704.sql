INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can add log entry',1,'add_logentry'),
	 ('Can change log entry',1,'change_logentry'),
	 ('Can delete log entry',1,'delete_logentry'),
	 ('Can view log entry',1,'view_logentry'),
	 ('Can add permission',2,'add_permission'),
	 ('Can change permission',2,'change_permission'),
	 ('Can delete permission',2,'delete_permission'),
	 ('Can view permission',2,'view_permission'),
	 ('Can add group',3,'add_group'),
	 ('Can change group',3,'change_group');
INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can delete group',3,'delete_group'),
	 ('Can view group',3,'view_group'),
	 ('Can add user',4,'add_user'),
	 ('Can change user',4,'change_user'),
	 ('Can delete user',4,'delete_user'),
	 ('Can view user',4,'view_user'),
	 ('Can add content type',5,'add_contenttype'),
	 ('Can change content type',5,'change_contenttype'),
	 ('Can delete content type',5,'delete_contenttype'),
	 ('Can view content type',5,'view_contenttype');
INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can add session',6,'add_session'),
	 ('Can change session',6,'change_session'),
	 ('Can delete session',6,'delete_session'),
	 ('Can view session',6,'view_session'),
	 ('Can add Категория',7,'add_category'),
	 ('Can change Категория',7,'change_category'),
	 ('Can delete Категория',7,'delete_category'),
	 ('Can view Категория',7,'view_category'),
	 ('Can add Пользователь',8,'add_user'),
	 ('Can change Пользователь',8,'change_user');
INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can delete Пользователь',8,'delete_user'),
	 ('Can view Пользователь',8,'view_user'),
	 ('Can add Заказ',9,'add_order'),
	 ('Can change Заказ',9,'change_order'),
	 ('Can delete Заказ',9,'delete_order'),
	 ('Can view Заказ',9,'view_order'),
	 ('Can add Транзакция',10,'add_transaction'),
	 ('Can change Транзакция',10,'change_transaction'),
	 ('Can delete Транзакция',10,'delete_transaction'),
	 ('Can view Транзакция',10,'view_transaction');
INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can add Отзыв',11,'add_review'),
	 ('Can change Отзыв',11,'change_review'),
	 ('Can delete Отзыв',11,'delete_review'),
	 ('Can view Отзыв',11,'view_review'),
	 ('Can add Отчет',12,'add_report'),
	 ('Can change Отчет',12,'change_report'),
	 ('Can delete Отчет',12,'delete_report'),
	 ('Can view Отчет',12,'view_report'),
	 ('Can add Сообщение',13,'add_message'),
	 ('Can change Сообщение',13,'change_message');
INSERT INTO public.auth_permission ("name",content_type_id,codename) VALUES
	 ('Can delete Сообщение',13,'delete_message'),
	 ('Can view Сообщение',13,'view_message'),
	 ('Can add Отклик',14,'add_proposal'),
	 ('Can change Отклик',14,'change_proposal'),
	 ('Can delete Отклик',14,'delete_proposal'),
	 ('Can view Отклик',14,'view_proposal');
INSERT INTO public.auth_user ("password",last_login,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined) VALUES
	 ('pbkdf2_sha256$1000000$eyY5SLrva4d6l5P4kuj1NR$kxWetsqDIxy6ZEqO3hDpfzDlATIJxSIcrbygjLM/1+0=','2026-02-17 07:14:33.420722+07',true,'admin','','','admin@frila.com',true,true,'2026-02-17 07:07:28.779406+07');
INSERT INTO public.categories ("name",slug,description,created_at) VALUES
	 ('Веб-разработка','web-dev','Создание сайтов, веб-приложений','2026-02-17 05:41:39.812623+07'),
	 ('Дизайн','design','Графический дизайн, логотипы, UI/UX','2026-02-17 05:41:39.817622+07'),
	 ('Тексты','content','Копирайтинг, переводы, редакция','2026-02-17 05:41:39.821624+07'),
	 ('Маркетинг','marketing','SMM, контекстная реклама, SEO','2026-02-17 05:41:39.824623+07'),
	 ('Программирование','programming','Desktop, мобильные приложения, скрипты','2026-02-17 05:41:39.828623+07'),
	 ('Видео','video','Монтаж, анимация, видеосъемка','2026-02-17 05:41:39.832624+07'),
	 ('Аудио','audio','Озвучка, музыка, звуковой дизайн','2026-02-17 05:41:39.836623+07'),
	 ('Консультации','consulting','Бизнес, юрист, психолог','2026-02-17 05:41:39.840622+07');
INSERT INTO public.django_content_type (app_label,model) VALUES
	 ('admin','logentry'),
	 ('auth','permission'),
	 ('auth','group'),
	 ('auth','user'),
	 ('contenttypes','contenttype'),
	 ('sessions','session'),
	 ('frilaapp','category'),
	 ('frilaapp','user'),
	 ('frilaapp','order'),
	 ('frilaapp','transaction');
INSERT INTO public.django_content_type (app_label,model) VALUES
	 ('frilaapp','review'),
	 ('frilaapp','report'),
	 ('frilaapp','message'),
	 ('frilaapp','proposal');
INSERT INTO public.django_migrations (app,"name",applied) VALUES
	 ('contenttypes','0001_initial','2026-02-17 05:00:36.843382+07'),
	 ('auth','0001_initial','2026-02-17 05:00:36.92444+07'),
	 ('admin','0001_initial','2026-02-17 05:00:36.947388+07'),
	 ('admin','0002_logentry_remove_auto_add','2026-02-17 05:00:36.957381+07'),
	 ('admin','0003_logentry_add_action_flag_choices','2026-02-17 05:00:36.968383+07'),
	 ('contenttypes','0002_remove_content_type_name','2026-02-17 05:00:36.989384+07'),
	 ('auth','0002_alter_permission_name_max_length','2026-02-17 05:00:37.000382+07'),
	 ('auth','0003_alter_user_email_max_length','2026-02-17 05:00:37.012382+07'),
	 ('auth','0004_alter_user_username_opts','2026-02-17 05:00:37.023406+07'),
	 ('auth','0005_alter_user_last_login_null','2026-02-17 05:00:37.034381+07');
INSERT INTO public.django_migrations (app,"name",applied) VALUES
	 ('auth','0006_require_contenttypes_0002','2026-02-17 05:00:37.037475+07'),
	 ('auth','0007_alter_validators_add_error_messages','2026-02-17 05:00:37.047414+07'),
	 ('auth','0008_alter_user_username_max_length','2026-02-17 05:00:37.066381+07'),
	 ('auth','0009_alter_user_last_name_max_length','2026-02-17 05:00:37.078383+07'),
	 ('auth','0010_alter_group_name_max_length','2026-02-17 05:00:37.091381+07'),
	 ('auth','0011_update_proxy_permissions','2026-02-17 05:00:37.103419+07'),
	 ('auth','0012_alter_user_first_name_max_length','2026-02-17 05:00:37.114381+07'),
	 ('frilaapp','0001_initial','2026-02-17 05:00:37.293381+07'),
	 ('sessions','0001_initial','2026-02-17 05:00:37.305381+07'),
	 ('frilaapp','0002_order_submitted_at_order_work_description_and_more','2026-02-17 05:53:26.028399+07');
INSERT INTO public.django_migrations (app,"name",applied) VALUES
	 ('frilaapp','0003_message_proposal','2026-02-17 22:16:43.031649+07'),
	 ('frilaapp','0004_alter_review_options_and_more','2026-02-17 23:57:33.609329+07');
INSERT INTO public.django_session (session_key,session_data,expire_date) VALUES
	 ('kq7phi8l1uh4hsl95vrpmqtyymp2whah','.eJyrViotTi2Kz0xRsjLWAbPzEnNTlazATCWISHxRfg5IKLm0uCQ_FyhcCwD89RLS:1vsUN1:MuWb4TqDbxTqLX4Wb3_nfEBaZ4YqLbMlBb2d1waPOZ0','2026-03-04 06:20:43.346166+07'),
	 ('i6m9qgua5a030pm2vc015yqgdtbilnej','.eJyrViotTi2Kz0xRsjLSAbPzEnNTlayUyvOLslOLlCBi8UX5OSDBtKLU1JzEvGSgRC0ATwYUUQ:1vs9FQ:Lj5tuekY5H3ABSVtV6iTgjzpTJ0htQQelW4kvBxPz2o','2026-03-03 07:47:28.192169+07'),
	 ('uz1x914biqem6ldu453k2rm1sj2yva8g','.eJyrViotTi2Kz0xRsjLWAbPzEnNTlazATCWISHxRfg5IKLm0uCQ_FyhcCwD89RLS:1vsO9i:_yLHlLUOX3Gh9MVSm1yE91VlWg2ilfAn3YqV7FtWZZ8','2026-03-03 23:42:34.426366+07');
INSERT INTO public.messages ("text",is_read,created_at,order_id,sender_id) VALUES
	 ('Привет',true,'2026-02-17 23:53:00.038013+07',5,3),
	 ('Приветик!',true,'2026-02-17 23:53:30.202435+07',5,2);
INSERT INTO public.order_history (order_id,old_status,new_status,changed_at) VALUES
	 (4,NULL,'new','2026-02-17 23:28:27.477431+07'),
	 (4,'new','in_progress','2026-02-17 23:42:06.170715+07'),
	 (4,'in_progress','completed','2026-02-17 23:42:51.979359+07'),
	 (5,NULL,'new','2026-02-17 23:46:50.515531+07'),
	 (5,'new','in_progress','2026-02-17 23:52:50.271653+07');
INSERT INTO public.orders (title,description,budget,status,created_at,updated_at,deadline,completed_at,category_id,customer_id,freelancer_id,submitted_at,work_description,work_file) VALUES
	 ('Сайт для -----','Сайт для ----',10000.00,'completed','2026-02-17 06:00:07.094396+07','2026-02-17 06:10:12.488596+07','2026-03-08 13:00:00+07',NULL,1,3,2,'2026-02-17 13:10:12.488596+07','готово','dsadwdwaxsdwdsadwadsad'),
	 ('Монтаж','Монтаж',5000.00,'completed','2026-02-17 05:42:49.566162+07','2026-02-17 07:00:07.831635+07','2026-02-27 07:00:00+07',NULL,6,3,2,'2026-02-17 14:00:07.830669+07','Сделано','ваарпорлоенк'),
	 ('Трек мегахайп','Трек мегахайп',10000.00,'completed','2026-02-17 07:47:04.429437+07','2026-02-17 07:48:00.08786+07','2026-02-18 15:47:00+07',NULL,7,3,2,'2026-02-17 14:48:00.08786+07','готово','вакенгшщджбюьтипавапр'),
	 ('Для создания приложения','Для создания приложения',2000.00,'completed','2026-02-17 23:28:27.47627+07','2026-02-17 23:42:51.977976+07','2026-02-18 10:33:00+07',NULL,8,3,2,'2026-02-18 06:42:51.977015+07','Готово','апрорнекуепрпеапипек'),
	 ('Текст для рекламы','Текст для рекламы',1000.00,'in_progress','2026-02-17 23:46:50.514544+07','2026-02-17 23:52:50.270148+07','2026-02-18 06:46:00+07',NULL,3,3,2,NULL,'',NULL);
INSERT INTO public.proposals (price,message,status,created_at,freelancer_id,order_id) VALUES
	 (2000.00,'Я лучший','accepted','2026-02-17 23:34:25.477065+07',2,4),
	 (1000.00,'Да','accepted','2026-02-17 23:47:19.600714+07',2,5);
INSERT INTO public.reports (report_type,file_path,file_format,date_from,date_to,status,created_at,user_id) VALUES
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 07:38:18.793387+07',2),
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 07:41:21.8649+07',2),
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 07:44:30.984383+07',2),
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 07:45:41.694748+07',2),
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 14:13:14.025947+07',2),
	 ('financial','','pdf','2026-02-01 07:00:00+07','2026-02-28 07:00:00+07','generated','2026-02-17 23:07:52.896036+07',2);
INSERT INTO public.reviews (rating,"comment",created_at,order_id,reviewer_id,reviewed_user_id) VALUES
	 (5,'Кайфф','2026-02-18 00:10:31.731331+07',3,3,2);
INSERT INTO public.transactions (amount,transaction_type,status,external_id,description,created_at,order_id,user_id) VALUES
	 (-10000.00,'payment','success','','Оплата заказа #2','2026-02-17 06:10:12.495595+07',2,3),
	 (-5000.00,'payment','success','','Оплата заказа #1','2026-02-17 07:00:07.835639+07',1,3),
	 (4500.00,'payment','success','','Выплата за заказ #1 (90%)','2026-02-17 07:00:07.83868+07',1,2),
	 (-500.00,'commission','success','','Комиссия сервиса за заказ #1 (10%)','2026-02-17 07:00:07.840635+07',1,2),
	 (-4500.00,'withdrawal','success','','Вывод на 34342345434543','2026-02-17 07:00:37.780725+07',NULL,2),
	 (10000.00,'deposit','success','','Пополнение через qiwi','2026-02-17 07:03:07.504691+07',NULL,2),
	 (1000.00,'deposit','success','','Пополнение через card','2026-02-17 07:45:11.221408+07',NULL,2),
	 (-5000.00,'withdrawal','success','','Вывод на 2345678909876543','2026-02-17 07:45:26.800927+07',NULL,2),
	 (-10000.00,'payment','success','','Оплата заказа #3','2026-02-17 07:48:00.090924+07',3,3),
	 (9000.00,'payment','success','','Выплата за заказ #3 (90%)','2026-02-17 07:48:00.093983+07',3,2);
INSERT INTO public.transactions (amount,transaction_type,status,external_id,description,created_at,order_id,user_id) VALUES
	 (-1000.00,'commission','success','','Комиссия сервиса за заказ #3 (10%)','2026-02-17 07:48:00.096984+07',3,2),
	 (5222.00,'deposit','success','','Пополнение через yoomoney','2026-02-17 14:12:25.110803+07',NULL,2),
	 (-567.00,'withdrawal','success','','Вывод на 34567890','2026-02-17 14:12:34.604226+07',NULL,2),
	 (-2000.00,'payment','success','','Оплата заказа #4','2026-02-17 23:42:51.981975+07',4,3),
	 (1800.00,'payment','success','','Выплата за заказ #4 (90%)','2026-02-17 23:42:51.985976+07',4,2),
	 (-200.00,'commission','success','','Комиссия сервиса за заказ #4 (10%)','2026-02-17 23:42:51.988977+07',4,2);
INSERT INTO public.users (username,email,password_hash,"role",is_active,phone,balance,rating,created_at,last_login) VALUES
	 ('worker','worker@mail.com','pbkdf2_sha256$1000000$SIvizEMFm15RYlw5LR6w79$b2hJionth8UFPkauAN0BkyLL8nsUvtpWUEuQlQu8b3k=','freelancer',true,'89999999999',21455.00,5.00,'2026-02-17 05:23:00.367397+07','2026-02-18 06:42:18.82483+07'),
	 ('user','user@mail.ru','pbkdf2_sha256$1000000$UBsYtte18RZX7IJ1BUwkgh$G7jgGK94Z7LQzxOhTZ+/8xavcSvMqDIL/vSPRi1oTR4=','customer',true,'89999999998',983000.00,0.00,'2026-02-17 05:25:15.918525+07','2026-02-18 13:20:43.340165+07'),
	 ('admin','admin@frila.com','pbkdf2_sha256$1000000$BNMdhEnnADJkN1jtyF1rVA$CY/phYkl3GrtFPw8caF4NwYmxnlHFQNn/8wd8NBwTCs=','admin',true,'',1000000.00,0.00,'2026-02-17 05:20:17.785307+07','2026-02-18 06:08:22.79011+07');
