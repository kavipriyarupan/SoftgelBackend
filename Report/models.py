# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Alarmserver(models.Model):
    text = models.TextField(db_column='Text', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    dynamicvalues = models.TextField(db_column='DynamicValues', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    id = models.TextField(db_column='Id',primary_key=True, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    alarmeventtype = models.TextField(db_column='AlarmEventType', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    alarmitemname = models.TextField(db_column='AlarmItemName', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    alarmitemdisplayname = models.TextField(db_column='AlarmItemDisplayName', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    state = models.TextField(db_column='State', db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    count = models.IntegerField(db_column='Count', blank=True, null=True)  # Field name made lowercase.
    acknowledgetime = models.DateTimeField(db_column='AcknowledgeTime', blank=True, null=True)  # Field name made lowercase.
    inactivetime = models.DateTimeField(db_column='InActiveTime', blank=True, null=True)  # Field name made lowercase.
    normaltime = models.DateTimeField(db_column='NormalTime', blank=True, null=True)  # Field name made lowercase.
    activetime = models.DateTimeField(db_column='ActiveTime', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'AlarmServer'


class Auditlog(models.Model):
    message = models.CharField(db_column='Message', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    description = models.CharField(db_column='Description', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    valuebefore = models.CharField(db_column='ValueBefore', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    valueafter = models.CharField(db_column='ValueAfter', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    timestamp = models.DateTimeField(db_column='TimeStamp', blank=True, null=True)  # Field name made lowercase.
    username = models.CharField(db_column='UserName', max_length=255, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    id = models.IntegerField(db_column='Id',primary_key=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'AuditLog'


class Logdata(models.Model):
    id = models.IntegerField(db_column='Id',primary_key=True)  # Field name made lowercase.
    time = models.DateTimeField(db_column='Time', blank=True, null=True)  # Field name made lowercase.
    conductivity = models.SmallIntegerField(db_column='CONDUCTIVITY', blank=True, null=True)  # Field name made lowercase.
    velocity = models.SmallIntegerField(db_column='VELOCITY', blank=True, null=True)  # Field name made lowercase.
    temperature = models.SmallIntegerField(db_column='TEMPERATURE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'LogData'


class Logdata1(models.Model):
    id = models.IntegerField(db_column='Id', primary_key=True)  # Field name made lowercase.
    time = models.DateTimeField(db_column='Time', blank=True, null=True)  # Field name made lowercase.
    rl_tem = models.SmallIntegerField(db_column='RL_TEM', blank=True, null=True)  # Field name made lowercase.
    vent_tem = models.SmallIntegerField(db_column='VENT_TEM', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'LogData1'
